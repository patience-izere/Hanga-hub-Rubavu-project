import { Fragment, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { Link } from "react-router-dom";

import type { Consequence, ProcedureStep, RendererMode, SceneDefinition } from "../../api/learning";
import {
  allOptions,
  completedActionCodes,
  formatDuration,
  stepOptions,
  type ActionOption,
  type Sequence,
} from "../../procedure/engine";
import {
  narrate,
  recordedNarration,
  speechAvailable,
  stopNarration,
  type NarrationFile,
} from "../../procedure/narration";
import { fallbackScene, sceneOffers } from "../../procedure/scene";
import { cue, setSoundEnabled, soundEnabled } from "../../procedure/sensory";
import { useLocale } from "../../i18n/LocaleProvider";
import type { MessageKey } from "../../i18n/messages";
import { ScenePlayer, type SceneEffect } from "./ScenePlayer";
import { useFloatingPanel } from "./useFloatingPanel";
import { useFullscreen } from "./useFullscreen";
import { useVrSupport } from "./vr/useVrSession";
import type { VrCard } from "./vr/VrStage";
import "../../styles/workspace.css";

export type ActionSource = "scene" | "accessible-controls" | "camera-ar";

export type WorkspaceFeedback = {
  /** Changes with every answer, so repeating the same mistake still replays its consequence. */
  id: number;
  correct: boolean;
  message: string;
  consequence?: Consequence | null;
  action?: string;
};

const modeLabel = (mode: RendererMode) => `ws.mode.${mode}` as MessageKey;
const modeNote = (mode: RendererMode) => `ws.modeNote.${mode}` as MessageKey;
const CONSEQUENCE_EFFECTS = new Set(["spark", "blown_fuse", "wrong_reading", "hazard", "damage"]);

export type ProcedureWorkspaceProps = {
  title: string;
  kicker: string;
  back?: { to: string; label: string };
  steps: ProcedureStep[];
  completedCodes: string[];
  sequence: Sequence;
  scene?: SceneDefinition | null;
  /** Things a learner may pick that are never right, offered among the actions. */
  distractors?: ActionOption[];
  /** Hide the order, the highlights and the per-step prompts. */
  independent: boolean;
  mode: RendererMode;
  modes?: Array<{ mode: RendererMode; available: boolean; recommended: boolean }> | null;
  onModeChange?(mode: RendererMode): void;
  guidance?: {
    value: "guided" | "independent";
    locked: boolean;
    onChange(value: "guided" | "independent"): void;
  } | null;
  busy: boolean;
  feedback: WorkspaceFeedback | null;
  onAction(action: string, source: ActionSource): void;
  /** Keeps the shuffled order of an unprompted action list stable for one attempt. */
  seed: number | string;
  startedAt?: string | null;
  language?: string;
  narrationFiles?: NarrationFile[];
  /** Replaces the built-in stage, for the camera and room AR renderers. */
  renderStage?(mode: RendererMode): ReactNode | null;
  /** Reference pictures or video shown in the simple view. */
  simpleMedia?: ReactNode;
  status?: ReactNode;
  hint?: ReactNode;
  footer: ReactNode;
};

type CardLayout = "beside" | "floating" | "hidden";
const CARD_LAYOUT_KEY = "opedu.workshop.cardLayout";

function storedCardLayout(): CardLayout {
  try {
    const value = localStorage.getItem(CARD_LAYOUT_KEY);
    if (value === "beside" || value === "floating" || value === "hidden") return value;
  } catch {
    // Storage unavailable: use the default.
  }
  return "floating";
}

/** Wide enough for the card to float over the scene without covering most of it. */
function useWideScreen() {
  const query = "(min-width: 901px)";
  const [wide, setWide] = useState(() => window.matchMedia?.(query).matches ?? true);
  useEffect(() => {
    const list = window.matchMedia?.(query);
    if (!list) return;
    const update = () => setWide(list.matches);
    list.addEventListener?.("change", update);
    return () => list.removeEventListener?.("change", update);
  }, []);
  return wide;
}

function Clock({ startedAt }: { startedAt: string }) {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(timer);
  }, []);
  const seconds = Math.max(0, (now - new Date(startedAt).getTime()) / 1000);
  // Long-running attempts (resumed another day) would show a meaningless number.
  if (seconds > 3 * 3600) return null;
  return (
    <span className="ws-clock" aria-hidden="true">
      {formatDuration(seconds)}
    </span>
  );
}

export function ProcedureWorkspace({
  title,
  kicker,
  back,
  steps,
  completedCodes,
  sequence,
  scene,
  distractors,
  independent,
  mode,
  modes,
  onModeChange,
  guidance,
  busy,
  feedback,
  onAction,
  seed,
  startedAt,
  language = "en",
  narrationFiles = [],
  renderStage,
  simpleMedia,
  status,
  hint,
  footer,
}: ProcedureWorkspaceProps) {
  const { t } = useLocale();
  const [sound, setSound] = useState(soundEnabled);
  // VR is offered beside the other views, so a learner with a headset sees the choice and one
  // without one sees why it is not there.
  const vrSupport = useVrSupport(Boolean(modes));
  const [vrRequest, setVrRequest] = useState(0);
  // Full screen takes the scene and the step card together: the card carries the instructions,
  // hazards and feedback, so it can be folded away but never lost.
  const bodyRef = useRef<HTMLDivElement>(null);
  const fullscreenButtonRef = useRef<HTMLButtonElement>(null);
  const fullscreen = useFullscreen(bodyRef);
  // In full screen the card sits beside the scene, floats over it like a stream's chat, or is
  // hidden behind a one-line strip. Floating needs room, so phones keep beside or hidden.
  const wide = useWideScreen();
  const [cardLayout, setCardLayout] = useState<CardLayout>(storedCardLayout);
  const [folded, setFolded] = useState(false);
  const layout: CardLayout = !fullscreen.active
    ? "beside"
    : cardLayout === "floating" && !wide
      ? "beside"
      : cardLayout;
  const panel = useFloatingPanel(bodyRef, layout === "floating");
  const chooseLayout = (value: CardLayout) => {
    setCardLayout(value);
    setFolded(false);
    try {
      localStorage.setItem(CARD_LAYOUT_KEY, value);
    } catch {
      // Not remembered this time; nothing else depends on it.
    }
  };
  const wasFull = useRef(false);
  useEffect(() => {
    if (fullscreen.active) {
      wasFull.current = true;
    } else if (wasFull.current) {
      // Back on the page: focus returns to the button that was used.
      wasFull.current = false;
      setFolded(false);
      fullscreenButtonRef.current?.focus();
    }
  }, [fullscreen.active]);
  const threeDAvailable = modes?.some((item) => item.mode === "desktop_3d" && item.available);
  const vrNote =
    vrSupport === "ready"
      ? t("ws.modeNote.vr")
      : vrSupport === "insecure"
        ? t("ws.vrNeedsHttps")
        : vrSupport === "checking"
          ? t("ws.vrChecking")
          : t("ws.vrNotHere");
  const free = sequence === "free";
  const currentStep = steps.find((step) => !completedCodes.includes(step.code)) ?? null;
  const done = steps.length > 0 && !currentStep;
  const prompted = !independent && !free;
  const activeScene = useMemo(
    () => scene ?? fallbackScene(steps, prompted ? currentStep : null),
    [scene, steps, prompted, currentStep],
  );
  const completedActions = useMemo(
    () => completedActionCodes(steps, completedCodes),
    [steps, completedCodes],
  );
  const usesScene = mode !== "accessible_2d";

  // Sound and vibration answer each action once.
  const lastFeedback = useRef<number | null>(null);
  useEffect(() => {
    if (!feedback || feedback.id === lastFeedback.current) return;
    lastFeedback.current = feedback.id;
    if (feedback.correct) cue(done ? "complete" : "correct");
    else cue(feedback.consequence?.effect ?? "wrong");
  }, [feedback, done]);

  useEffect(() => stopNarration, []);

  const sceneEffect = useMemo<SceneEffect | null>(
    () =>
      feedback && !feedback.correct && feedback.action
        ? {
            id: feedback.id,
            kind: feedback.consequence?.effect ?? "none",
            action: feedback.action,
          }
        : null,
    [feedback],
  );

  const options: ActionOption[] = prompted
    ? currentStep
      ? stepOptions(currentStep)
      : []
    : allOptions(steps, distractors ?? scene?.extra_actions ?? [], seed);
  const doneActions = new Set(
    steps.filter((step) => completedCodes.includes(step.code)).map((step) => step.action_code),
  );
  // Buttons are always there; when the scene offers the same actions they step back so the
  // workshop stays the main way to act.
  const sceneCovers =
    usesScene &&
    mode === "desktop_3d" &&
    options.every((option) => sceneOffers(activeScene, option.action_code));

  const narrationText = currentStep ? `${currentStep.title}. ${currentStep.instruction}` : "";
  const recorded = currentStep
    ? recordedNarration(narrationFiles, currentStep.code, language)
    : null;
  const canListen =
    Boolean(currentStep) && prompted && (recorded !== null || speechAvailable(language));

  const optionButtons = (
    <div className={`ws-options${options.length > 4 ? " is-many" : ""}`}>
      {options.map((option) => {
        const finished = !prompted && doneActions.has(option.action_code);
        return (
          <button
            key={option.action_code}
            type="button"
            className={`ws-option${finished ? " is-done" : ""}`}
            disabled={busy || finished}
            onClick={() => onAction(option.action_code, "accessible-controls")}
          >
            <span>{option.label}</span>
            {finished ? <small>{t("ws.done")}</small> : null}
          </button>
        );
      })}
    </div>
  );

  // Inside a headset the page is out of sight, so the scene carries the same card.
  const vrCardValue: VrCard = {
    ...(done
      ? { heading: t("ws.allDone"), title: t("ws.readyToFinish"), body: t("ws.readyText") }
      : prompted && currentStep
        ? {
            heading: currentStep.safety_critical
              ? `${t("ws.stepOf", { n: currentStep.order, total: steps.length })} · ${t("ws.safetyStep")}`
              : t("ws.stepOf", { n: currentStep.order, total: steps.length }),
            title: currentStep.title,
            body: currentStep.instruction,
            hazards: currentStep.hazards?.map((hazard) => `${hazard.title}. ${hazard.mitigation}`),
          }
        : free
          ? {
              heading: t("ws.stillToFind", { n: steps.length - completedCodes.length }),
              title: currentStep?.instruction ?? t("ws.lookAround"),
              body: t("ws.freeText"),
            }
          : {
              heading: t("ws.noGuidance"),
              title: t("ws.noGuidanceTitle"),
              body: t("ws.noGuidanceText"),
            }),
    feedback: feedback ? { correct: feedback.correct, text: feedback.message } : null,
    options: done
      ? []
      : options
          .filter((option) => !sceneOffers(activeScene, option.action_code))
          .map((option) => ({
            action_code: option.action_code,
            label: option.label,
            done: !prompted && doneActions.has(option.action_code),
          })),
  };
  // Keyed by content: the card is repainted in the headset only when its words change.
  const vrCardKey = JSON.stringify(vrCardValue);
  const vrCard = useMemo<VrCard>(() => JSON.parse(vrCardKey) as VrCard, [vrCardKey]);

  const customStage = renderStage?.(mode) ?? null;

  return (
    <section className={`ws ws-mode-${mode}`}>
      <header className="ws-header">
        <div className="ws-heading">
          {back ? (
            <Link className="back-link" to={back.to}>
              ← {back.label}
            </Link>
          ) : null}
          <span className="eyebrow">{kicker}</span>
          <h1>{title}</h1>
        </div>
        <div className="ws-tools">
          {startedAt ? <Clock startedAt={startedAt} /> : null}
          <div
            className="ws-count"
            aria-label={`${completedCodes.length} of ${steps.length} steps complete`}
          >
            <strong>
              {completedCodes.length}/{steps.length}
            </strong>
            <span>{free ? t("ws.found") : t("ws.steps")}</span>
          </div>
          <button
            type="button"
            className="ws-icon-button"
            aria-pressed={sound}
            onClick={() => {
              setSoundEnabled(!sound);
              setSound(!sound);
            }}
          >
            {sound ? t("ws.soundOn") : t("ws.soundOff")}
          </button>
        </div>
      </header>

      <ol className="ws-rail" aria-hidden="true">
        {steps.map((step) => (
          <li
            key={step.code}
            className={
              completedCodes.includes(step.code)
                ? "is-done"
                : prompted && step.code === currentStep?.code
                  ? "is-current"
                  : undefined
            }
          />
        ))}
      </ol>

      {modes || guidance ? (
        <details className="ws-settings">
          <summary>
            {t("ws.view")} <strong>{t(modeLabel(mode))}</strong>
            {guidance ? (
              <> · {guidance.value === "guided" ? t("ws.withGuidance") : t("ws.withoutGuidance")}</>
            ) : null}
          </summary>
          {modes ? (
            <div className="ws-setting-group" role="group" aria-label="How to practise">
              {modes.map((item) => (
                <Fragment key={item.mode}>
                  <button
                    type="button"
                    aria-pressed={mode === item.mode}
                    disabled={!item.available}
                    onClick={() => onModeChange?.(item.mode)}
                  >
                    <strong>
                      {t(modeLabel(item.mode))}
                      {item.recommended ? ` · ${t("ws.recommended")}` : ""}
                    </strong>
                    <small>{item.available ? t(modeNote(item.mode)) : t("ws.notAvailable")}</small>
                  </button>
                  {item.mode === "desktop_3d" ? (
                    <button
                      type="button"
                      className="ws-setting-vr"
                      disabled={vrSupport !== "ready" || !threeDAvailable}
                      onClick={() => {
                        if (mode !== "desktop_3d") onModeChange?.("desktop_3d");
                        setVrRequest(performance.now());
                      }}
                    >
                      <strong>{t("ws.mode.vr")}</strong>
                      <small>{vrNote}</small>
                    </button>
                  ) : null}
                </Fragment>
              ))}
            </div>
          ) : null}
          {guidance ? (
            <div className="ws-setting-group" role="group" aria-label="Guidance">
              {(["guided", "independent"] as const).map((value) => (
                <button
                  key={value}
                  type="button"
                  aria-pressed={guidance.value === value}
                  disabled={guidance.locked && guidance.value !== value}
                  onClick={() => guidance.onChange(value)}
                >
                  <strong>
                    {value === "guided" ? t("ws.withGuidance") : t("ws.withoutGuidance")}
                  </strong>
                  <small>{value === "guided" ? t("ws.guidedNote") : t("ws.unguidedNote")}</small>
                </button>
              ))}
              {guidance.locked ? <p className="field-note">{t("ws.guidanceLocked")}</p> : null}
            </div>
          ) : null}
        </details>
      ) : null}

      <div
        ref={bodyRef}
        className={`ws-body${fullscreen.active ? " is-full" : ""}${
          fullscreen.state === "pinned" ? " is-pinned" : ""
        }${layout === "hidden" ? " is-card-hidden" : ""}${
          layout === "floating" ? " is-card-floating" : ""
        }`}
      >
        <div className="ws-stage">
          {mode !== "accessible_2d" || fullscreen.active ? (
            <div className="ws-full-controls">
              <button
                ref={fullscreenButtonRef}
                type="button"
                aria-pressed={fullscreen.active}
                onClick={() => void (fullscreen.active ? fullscreen.exit() : fullscreen.enter())}
              >
                {fullscreen.active ? t("ws.exitFullScreen") : t("ws.fullScreen")}
              </button>
              {fullscreen.active ? (
                <div className="ws-layout-choice" role="group" aria-label={t("ws.stepsLayout")}>
                  <span aria-hidden="true">{t("ws.stepsLayout")}</span>
                  {(["beside", "floating", "hidden"] as const)
                    .filter((value) => value !== "floating" || wide)
                    .map((value) => (
                      <button
                        key={value}
                        type="button"
                        aria-pressed={layout === value}
                        onClick={() => chooseLayout(value)}
                      >
                        {t(`ws.layout.${value}` as MessageKey)}
                      </button>
                    ))}
                </div>
              ) : null}
            </div>
          ) : null}
          {layout === "hidden" || (layout === "floating" && folded) ? (
            <div className="ws-full-step" role="status" aria-live="polite">
              <span>{vrCard.heading}</span>
              <strong>{vrCard.title}</strong>
              {vrCard.hazards?.map((hazard) => (
                <em key={hazard}>⚠ {hazard}</em>
              ))}
              {vrCard.feedback?.text ? (
                <b className={vrCard.feedback.correct ? "is-correct" : "is-incorrect"}>
                  {vrCard.feedback.text}
                </b>
              ) : null}
            </div>
          ) : null}
          {customStage ??
            (usesScene ? (
              <ScenePlayer
                scene={activeScene}
                steps={steps}
                completedActions={completedActions}
                currentAction={prompted ? (currentStep?.action_code ?? null) : null}
                disabled={busy}
                onAction={(action) => onAction(action, "scene")}
                effect={sceneEffect}
                vrCard={vrCard}
                vrRequest={vrRequest}
              />
            ) : (
              <div className="ws-simple" role="region" aria-label="Accessible lesson">
                <span className="eyebrow">{t("ws.simpleView")}</span>
                <p>{t("ws.simpleText")}</p>
                {simpleMedia}
              </div>
            ))}
          {status}
        </div>

        <aside
          className={`ws-card${layout === "floating" ? " is-floating" : ""}${
            layout === "floating" && folded ? " is-folded" : ""
          }`}
          aria-live="polite"
          style={
            layout === "floating" && panel.rect
              ? {
                  left: panel.rect.left,
                  top: panel.rect.top,
                  width: panel.rect.width,
                  height: folded ? undefined : panel.rect.height,
                }
              : undefined
          }
        >
          {layout === "floating" ? (
            <div
              className="ws-card-bar"
              onDoubleClick={panel.reset}
              {...{
                onPointerDown: panel.moveHandle.onPointerDown,
                onPointerMove: panel.moveHandle.onPointerMove,
                onPointerUp: panel.moveHandle.onPointerUp,
                onPointerCancel: panel.moveHandle.onPointerCancel,
              }}
            >
              <span
                className="ws-card-grip"
                role="button"
                tabIndex={0}
                aria-label={t("ws.movePanel")}
                title={t("ws.movePanel")}
                onKeyDown={panel.moveHandle.onKeyDown}
              >
                ⠿
              </span>
              <span className="ws-card-bar-title">{vrCard.heading}</span>
              <button
                type="button"
                aria-expanded={!folded}
                onClick={() => setFolded((value) => !value)}
              >
                {folded ? t("ws.unfoldPanel") : t("ws.foldPanel")}
              </button>
            </div>
          ) : null}
          {done ? (
            <>
              <div className="ws-step-count">{t("ws.allDone")}</div>
              <h2>{t("ws.readyToFinish")}</h2>
              <p>{t("ws.readyText")}</p>
            </>
          ) : prompted && currentStep ? (
            <>
              <div className="ws-step-count">
                {t("ws.stepOf", { n: currentStep.order, total: steps.length })}
                {currentStep.safety_critical ? (
                  <span className="ws-safety">{t("ws.safetyStep")}</span>
                ) : null}
              </div>
              <h2>{currentStep.title}</h2>
              <p>{currentStep.instruction}</p>
              {currentStep.hazards?.map((hazard) => (
                <p className="ws-hazard" key={hazard.code}>
                  <strong>{hazard.title}.</strong> {hazard.mitigation}
                </p>
              ))}
              {canListen ? (
                <button
                  type="button"
                  className="ws-listen"
                  onClick={() => narrate(narrationText, language, recorded)}
                >
                  {t("ws.listen")}
                </button>
              ) : null}
            </>
          ) : free ? (
            <>
              <div className="ws-step-count">
                {t("ws.stillToFind", { n: steps.length - completedCodes.length })}
              </div>
              <h2>{currentStep?.instruction ?? t("ws.lookAround")}</h2>
              <p>{t("ws.freeText")}</p>
            </>
          ) : (
            <>
              <div className="ws-step-count">{t("ws.noGuidance")}</div>
              <h2>{t("ws.noGuidanceTitle")}</h2>
              <p>{t("ws.noGuidanceText")}</p>
            </>
          )}

          {feedback ? (
            <div
              className={`ws-feedback ${feedback.correct ? "is-correct" : "is-incorrect"}${
                feedback.consequence && feedback.consequence.effect !== "none"
                  ? ` is-${feedback.consequence.effect}`
                  : ""
              }`}
              role="status"
            >
              {!feedback.correct && feedback.consequence ? (
                <strong>
                  {CONSEQUENCE_EFFECTS.has(feedback.consequence.effect)
                    ? t(`ws.effect.${feedback.consequence.effect}` as MessageKey)
                    : t("ws.notThat")}
                </strong>
              ) : null}
              <span>{feedback.message}</span>
            </div>
          ) : null}

          {done || options.length === 0 ? null : sceneCovers ? (
            <details className="ws-buttons-toggle">
              <summary>{t("ws.useButtons")}</summary>
              {optionButtons}
            </details>
          ) : (
            <div className="ws-buttons">
              {prompted && options.length > 1 ? <h3>{t("ws.chooseOne")}</h3> : null}
              {!prompted ? <h3>{free ? t("ws.whatCanYouSee") : t("ws.actions")}</h3> : null}
              {optionButtons}
            </div>
          )}

          {hint}

          {prompted && steps.length > 1 ? (
            <details className="ws-steps">
              <summary>{t("ws.allSteps")}</summary>
              <ol>
                {steps.map((step) => (
                  <li
                    key={step.code}
                    className={completedCodes.includes(step.code) ? "is-done" : undefined}
                    aria-current={step.code === currentStep?.code ? "step" : undefined}
                  >
                    {step.title}
                  </li>
                ))}
              </ol>
            </details>
          ) : null}

          <div className="ws-footer">{footer}</div>
          {layout === "floating" && !folded ? (
            <span
              className="ws-card-resize"
              role="button"
              tabIndex={0}
              aria-label={t("ws.resizePanel")}
              title={t("ws.resizePanel")}
              {...panel.resizeHandle}
            />
          ) : null}
        </aside>
      </div>
    </section>
  );
}
