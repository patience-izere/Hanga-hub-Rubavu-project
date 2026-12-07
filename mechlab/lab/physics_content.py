"""Physics for Senior 2 and Senior 4, loaded by ``manage.py load_lessons``.

The units, their order and their key competences follow the Rwanda Basic Education Board (REB)
Physics books for Senior 2 and Senior 4 (© 2020 REB, property of the Government of Rwanda). The
questions, worked situations and explanations below are written for OPedu; no text is copied from
the books. Teachers should review the content before learners are assessed with it.

Each unit is one module with one practice lesson. A lesson is a short virtual investigation: every
step asks the learner to decide something (a reading, a calculation, a safe action), and every
wrong choice explains what went wrong. No lesson needs its own 3D scene: the workshop builds one
from the choices, so a teacher can add lessons to any unit without code.

g is taken as 9.8 m/s² throughout unless a step says otherwise.
"""

from __future__ import annotations

CREDIT = (
    "Units and competences follow the REB Physics books for Senior 2 and Senior 4 (© 2020 Rwanda "
    "Basic Education Board). Questions and explanations are written for OPedu."
)


def _ask(code, title, question, explanation, options, *, safety=False, hint=None):
    """One decision. ``options`` are (key, label) for the right answer and (key, label, why) or
    (key, label, why, effect) for the wrong ones."""

    return {
        "code": code,
        "title": title,
        "question": question,
        "explanation": explanation,
        "options": options,
        "safety": safety,
        "hint": hint,
    }


def _check(code, prompt, options, answer, explanation):
    return {
        "code": code,
        "prompt": prompt,
        "options": [{"code": key, "label": label} for key, label in options],
        "answer": answer,
        "explanation": explanation,
    }


def _lesson(
    competency,
    slug,
    title,
    summary,
    objectives,
    steps,
    checks,
    *,
    minutes=20,
    safety_notes=(),
):
    """A lesson spec in the shape ``seed_demo`` loads, built from plain questions."""

    built = []
    for order, item in enumerate(steps, start=1):
        prefix = item["code"].replace("-", "_")
        choices, mistakes, correct = [], {}, []
        for option in item["options"]:
            key, label = option[0], option[1]
            action = f"{prefix}_{key}"
            choices.append({"action_code": action, "label": label})
            if len(option) == 2:
                correct.append(action)
                continue
            effect = option[3] if len(option) > 3 else ("hazard" if item["safety"] else "none")
            mistakes[action] = {"effect": effect, "message": option[2]}
        if len(correct) != 1:
            raise ValueError(f"{slug}/{item['code']} needs exactly one right answer.")
        step = {
            "order": order,
            "code": item["code"],
            "title": item["title"],
            "instruction": item["question"],
            "action_code": correct[0],
            "feedback": item["explanation"],
            "safety_critical": item["safety"],
            "competency_codes": [competency],
            "choices": choices,
            "mistakes": mistakes,
        }
        if item["hint"]:
            step["hints"] = [{"code": "hint", "text": item["hint"], "points_penalty": 2}]
        built.append(step)
    return {
        "slug": slug,
        "title": title,
        "summary": summary,
        "objectives": list(objectives),
        "safety_notes": list(safety_notes),
        "estimated_minutes": minutes,
        "competencies": [competency],
        "scenario_version": 1,
        "scenario_title": title,
        "steps": built,
        "knowledge_check": {"questions": checks},
    }


# =============================================================================================
# Senior 2
# =============================================================================================

S2_MEASUREMENT = _lesson(
    "PHY-S2-01",
    "s2-errors-in-measurement",
    "Measuring Well: Errors and Uncertainty",
    "Time a pendulum, read instruments properly and report a result with its uncertainty.",
    [
        "Tell parallax, zero and random errors apart and reduce each one.",
        "Find a best value and its uncertainty from repeated readings.",
        "Count significant figures and round a result sensibly.",
    ],
    [
        _ask(
            "parallax",
            "Read the scale",
            "You read a metre rule with your eye above and to the left of the mark, every time. "
            "What goes wrong, and how do you avoid it?",
            "Reading at an angle shifts every reading the same way: a parallax error. Put your eye "
            "level with, and square to, the mark.",
            [
                ("parallax", "Parallax: look straight at the mark"),
                (
                    "zero",
                    "Zero error: check the end of the rule",
                    "A zero error comes from an instrument that does not start at zero. Here the "
                    "problem is where your eye is.",
                ),
                (
                    "random",
                    "Nothing: errors cancel out",
                    "An error that is the same every time does not cancel. It shifts every reading "
                    "one way.",
                ),
            ],
        ),
        _ask(
            "zero-error",
            "Correct a zero error",
            "A spring balance reads 0.2 N with nothing hanging on it. With a stone hanging it reads "
            "3.6 N. What does the stone weigh?",
            "Subtract the zero error: 3.6 N − 0.2 N = 3.4 N.",
            [
                ("34", "3.4 N"),
                (
                    "38",
                    "3.8 N",
                    "The balance already reads 0.2 N too much. Subtract it, do not add it.",
                ),
                ("36", "3.6 N", "That ignores the 0.2 N the balance shows with nothing on it."),
            ],
            hint="What does the balance show when nothing hangs on it?",
        ),
        _ask(
            "best-value",
            "Find the best value",
            "Five timings of 10 swings: 15.2 s, 15.4 s, 15.1 s, 15.3 s and 15.5 s. What is the best "
            "value?",
            "The mean of repeated readings is the best value: 76.5 s ÷ 5 = 15.3 s. Repeating reduces "
            "the effect of random errors such as reaction time.",
            [
                ("mean", "15.3 s"),
                ("max", "15.5 s", "The largest reading is not more trustworthy than the others."),
                ("sum", "76.5 s", "That is the total of five readings. Divide by 5."),
                ("min", "15.1 s", "The smallest reading is not more trustworthy than the others."),
            ],
        ),
        _ask(
            "uncertainty",
            "State the uncertainty",
            "Using the same five readings (15.1 s to 15.5 s), how should you report the time?",
            "Half the range is a fair uncertainty: (15.5 − 15.1) ÷ 2 = 0.2 s, so 15.3 ± 0.2 s.",
            [
                ("half", "15.3 ± 0.2 s"),
                (
                    "range",
                    "15.3 ± 0.4 s",
                    "0.4 s is the whole range. The readings spread 0.2 s each side.",
                ),
                ("tiny", "15.300 ± 0.001 s", "The readings do not support that many figures."),
            ],
        ),
        _ask(
            "sig-figs",
            "Count significant figures",
            "A length is written as 0.004 50 m. How many significant figures does it have?",
            "Leading zeros only place the decimal point. 4, 5 and the final 0 are significant: three "
            "figures.",
            [
                ("three", "3"),
                ("six", "6", "Zeros in front of the first non-zero digit are not significant."),
                (
                    "two",
                    "2",
                    "A zero written after the decimal point at the end was measured, so it counts.",
                ),
            ],
        ),
        _ask(
            "accuracy",
            "Precise or accurate?",
            "The true value of g is 9.8 m/s². Group A measures 9.2, 9.2 and 9.3. Group B measures "
            "9.5, 10.1 and 9.8. Which describes group A?",
            "Group A's readings agree closely (precise) but are all far from 9.8 (not accurate): a "
            "sign of a systematic error.",
            [
                ("precise", "Precise but not accurate"),
                (
                    "accurate",
                    "Accurate but not precise",
                    "That describes group B: scattered readings whose mean is close to 9.8.",
                ),
                (
                    "both",
                    "Precise and accurate",
                    "All three readings are well below the true value.",
                ),
            ],
        ),
    ],
    [
        _check(
            "round",
            "Round 3.456 to two significant figures.",
            [("a", "3.5"), ("b", "3.4"), ("c", "3.46")],
            "a",
            "Look at the third figure (5): round up, giving 3.5.",
        ),
        _check(
            "fundamental",
            "Which of these is a fundamental quantity?",
            [("mass", "Mass"), ("speed", "Speed"), ("force", "Force")],
            "mass",
            "Speed and force are derived from length, mass and time.",
        ),
        _check(
            "dimension",
            "What are the dimensions of velocity?",
            [("a", "L T⁻¹"), ("b", "L T⁻²"), ("c", "M L T⁻¹")],
            "a",
            "Velocity is length divided by time.",
        ),
    ],
)

S2_MOTION = _lesson(
    "PHY-S2-02",
    "s2-linear-motion",
    "Linear Motion: A Moto, a Falling Ball and a Pendulum",
    "Use the equations of uniformly accelerated motion, then measure g with a pendulum.",
    [
        "Calculate acceleration, distance and stopping distance in straight-line motion.",
        "Describe the motion of a freely falling body.",
        "Use a simple pendulum to find the acceleration due to gravity.",
    ],
    [
        _ask(
            "acceleration",
            "Pull away",
            "A moto starts from rest and reaches 12 m/s in 4 s. What is its acceleration?",
            "a = (v − u) ÷ t = (12 − 0) ÷ 4 = 3 m/s².",
            [
                ("3", "3 m/s²"),
                (
                    "48",
                    "48 m/s²",
                    "Acceleration is change in velocity divided by time, not multiplied.",
                ),
                ("033", "0.33 m/s²", "That is time divided by velocity. Turn it the other way up."),
            ],
        ),
        _ask(
            "distance",
            "How far?",
            "How far does the moto travel in those 4 s?",
            "s = ut + ½at² = 0 + ½ × 3 × 4² = 24 m.",
            [
                ("24", "24 m"),
                ("48", "48 m", "You left out the ½ in s = ut + ½at²."),
                ("12", "12 m", "Use s = ut + ½at² with a = 3 m/s² and t = 4 s."),
            ],
            hint="Average speed is (0 + 12) ÷ 2. Multiply by the time.",
        ),
        _ask(
            "braking",
            "Brake to a stop",
            "Travelling at 12 m/s, the rider brakes steadily and stops in 18 m. What is the "
            "deceleration?",
            "v² = u² + 2as gives 0 = 144 + 36a, so a = −4 m/s²: a deceleration of 4 m/s².",
            [
                ("4", "4 m/s²"),
                ("8", "8 m/s²", "u² ÷ s forgets the 2 in v² = u² + 2as."),
                ("067", "0.67 m/s²", "Speed divided by distance is not an acceleration."),
            ],
        ),
        _ask(
            "fall-time",
            "Drop a ball",
            "A ball is dropped from a balcony 19.6 m above the ground. Ignoring air resistance, how "
            "long does it take to land?",
            "h = ½gt², so t = √(2h ÷ g) = √(2 × 19.6 ÷ 9.8) = √4 = 2 s.",
            [
                ("2", "2 s"),
                ("4", "4 s", "2h ÷ g gives t², not t. Take the square root."),
                ("14", "1.4 s", "You left out the ½ in h = ½gt²."),
            ],
        ),
        _ask(
            "fall-speed",
            "Speed at the ground",
            "How fast is the ball moving just before it lands?",
            "v = gt = 9.8 × 2 = 19.6 m/s.",
            [
                ("196", "19.6 m/s"),
                ("98", "9.8 m/s", "That is the speed after 1 s. The fall lasts 2 s."),
                ("392", "39.2 m/s", "v = gt, not 2gt."),
            ],
        ),
        _ask(
            "pendulum",
            "Measure g with a pendulum",
            "A pendulum 1.00 m long makes 20 swings in 40.1 s. Using T = 2π√(L ÷ g), what is g?",
            "T = 40.1 ÷ 20 = 2.005 s, and g = 4π²L ÷ T² = 39.5 ÷ 4.02 ≈ 9.8 m/s². Timing 20 swings "
            "makes your reaction time a small part of the total.",
            [
                ("98", "About 9.8 m/s²"),
                ("197", "About 19.7 m/s²", "You divided by T, not by T²."),
                (
                    "0025",
                    "About 0.025 m/s²",
                    "40.1 s is the time for 20 swings. Divide by 20 to get the period first.",
                ),
            ],
            hint="First find the time for one swing.",
        ),
    ],
    [
        _check(
            "slope",
            "What does the slope of a velocity-time graph give?",
            [("a", "Acceleration"), ("b", "Distance"), ("c", "Speed")],
            "a",
            "Slope is change in velocity per unit time. The area under the graph is displacement.",
        ),
        _check(
            "top",
            "A ball is thrown straight up. At the top of its flight:",
            [
                ("a", "velocity is zero, acceleration is 9.8 m/s² downward"),
                ("b", "velocity and acceleration are both zero"),
                ("c", "velocity is zero and there is no force on it"),
            ],
            "a",
            "Gravity never switches off, so the acceleration stays 9.8 m/s² downward.",
        ),
        _check(
            "feather",
            "In a vacuum, a feather and a stone are dropped together. Which lands first?",
            [("a", "They land together"), ("b", "The stone"), ("c", "The feather")],
            "a",
            "Without air resistance every body falls with the same acceleration.",
        ),
    ],
    minutes=25,
)

S2_FRICTION = _lesson(
    "PHY-S2-03",
    "s2-frictional-force",
    "Friction: Push a Box, Ride a Wet Road",
    "Find the force needed to start and keep a load moving, then use friction safely on the road.",
    [
        "Use coefficients of static and kinetic friction.",
        "Explain when friction helps and when it should be reduced.",
        "Relate road conditions to stopping distance.",
    ],
    [
        _ask(
            "static",
            "Start it moving",
            "A box weighing 200 N rests on a floor. The coefficient of static friction is 0.4. What "
            "is the smallest push that starts it moving?",
            "Maximum static friction = μs × R = 0.4 × 200 N = 80 N. A push just above 80 N starts it.",
            [
                ("80", "80 N"),
                ("500", "500 N", "Multiply the normal force by μ; do not divide."),
                ("200", "200 N", "200 N is the weight. Friction is a fraction of it here."),
            ],
        ),
        _ask(
            "kinetic",
            "Keep it moving",
            "Once the box slides, the coefficient of kinetic friction is 0.3. What push keeps it "
            "moving at a steady speed?",
            "At steady speed the forces balance: push = μk × R = 0.3 × 200 N = 60 N. Kinetic friction "
            "is less than the maximum static friction.",
            [
                ("60", "60 N"),
                ("80", "80 N", "80 N is needed to start it. Sliding friction is smaller."),
                ("0", "No push at all", "Friction slows a sliding box, so a push is still needed."),
            ],
        ),
        _ask(
            "net-force",
            "Push harder",
            "While it slides you push with 70 N. What happens?",
            "The net force is 70 N − 60 N = 10 N forward, so the box speeds up.",
            [
                ("faster", "It speeds up"),
                ("steady", "It keeps a steady speed", "Steady speed needs exactly 60 N."),
                ("stops", "It slows down and stops", "70 N is more than the 60 N of friction."),
            ],
        ),
        _ask(
            "reduce",
            "A stiff bicycle",
            "A bicycle chain squeaks and the pedals are hard to turn. What is the best fix?",
            "Oil makes a thin layer between the metal surfaces, so they rub less: less friction, less "
            "wear and less wasted energy.",
            [
                ("oil", "Oil the chain"),
                ("sand", "Rub sand on the chain", "Sand adds roughness and wear."),
                ("brake", "Tighten the brakes", "That adds friction where you do not want it."),
            ],
        ),
        _ask(
            "tyres",
            "Why the tread?",
            "Why do moto tyres have deep tread?",
            "The grooves push water away so rubber keeps touching the road: grip comes from "
            "friction.",
            [
                ("grip", "To keep friction with the road when it is wet"),
                (
                    "speed",
                    "To reduce friction so the moto goes faster",
                    "Without grip you cannot steer or stop.",
                ),
                ("look", "Only for decoration", "Bald tyres are dangerous, especially in rain."),
            ],
        ),
        _ask(
            "wet-road",
            "Rain on the hill",
            "You are riding down a steep road after heavy rain. What should you do?",
            "Wet roads give less friction, so stopping takes longer. Slow down early and leave a "
            "bigger gap.",
            [
                ("slow", "Slow down early and leave a bigger gap"),
                (
                    "late",
                    "Keep speed and brake hard at the bottom",
                    "Hard braking on a wet road can lock the wheel and skid: friction is too low.",
                ),
                (
                    "close",
                    "Follow the vehicle in front closely",
                    "Your stopping distance is longer in the wet, so you need more room, not less.",
                ),
            ],
            safety=True,
        ),
    ],
    [
        _check(
            "direction",
            "Friction always acts:",
            [
                ("a", "against the relative motion"),
                ("b", "downwards"),
                ("c", "in the direction of motion"),
            ],
            "a",
            "Friction opposes sliding (or the tendency to slide) between surfaces.",
        ),
        _check(
            "depends",
            "For a block sliding on a table, friction depends mainly on:",
            [
                ("a", "the surfaces and the normal force"),
                ("b", "the area of contact"),
                ("c", "the speed only"),
            ],
            "a",
            "F = μR: the nature of the surfaces sets μ and the normal force sets R.",
        ),
        _check(
            "useful",
            "Which is an example of useful friction?",
            [
                ("a", "Walking without slipping"),
                ("b", "Wear in an engine"),
                ("c", "Heat in a bearing"),
            ],
            "a",
            "Your shoe pushes back on the ground and friction pushes you forward.",
        ),
    ],
    safety_notes=["Wet or dusty roads give less grip: slow down and leave more room."],
)

S2_PRESSURE = _lesson(
    "PHY-S2-04",
    "s2-density-and-pressure",
    "Density and Pressure in Solids and Liquids",
    "Find the density of a stone, then work out pressures under blocks, blades and water.",
    [
        "Find density from mass and displaced volume.",
        "Calculate pressure from force and area, and explain everyday uses.",
        "Calculate pressure at a depth in a liquid.",
    ],
    [
        _ask(
            "volume",
            "Measure the stone",
            "A stone of mass 150 g is lowered into a measuring cylinder. The water rises from 40 cm³ "
            "to 100 cm³. What is the stone's density?",
            "Volume = 100 − 40 = 60 cm³, so density = 150 g ÷ 60 cm³ = 2.5 g/cm³.",
            [
                ("25", "2.5 g/cm³"),
                ("375", "3.75 g/cm³", "40 cm³ is the water, not the stone. Use the rise: 60 cm³."),
                ("15", "1.5 g/cm³", "100 cm³ is water and stone together. Use the rise: 60 cm³."),
                ("04", "0.4 g/cm³", "Density is mass ÷ volume, not volume ÷ mass."),
            ],
        ),
        _ask(
            "units",
            "Change the units",
            "What is 2.5 g/cm³ in kg/m³?",
            "1 g/cm³ = 1000 kg/m³, so 2.5 g/cm³ = 2500 kg/m³.",
            [
                ("2500", "2500 kg/m³"),
                (
                    "25",
                    "25 kg/m³",
                    "There are 1 000 000 cm³ in a m³ and 1000 g in a kg: multiply by 1000.",
                ),
                ("2500000", "2 500 000 kg/m³", "Change grams to kilograms too: divide by 1000."),
            ],
        ),
        _ask(
            "block",
            "Pressure under a block",
            "A block weighing 60 N rests on a face of area 0.02 m². What pressure does it exert?",
            "P = F ÷ A = 60 ÷ 0.02 = 3000 Pa.",
            [
                ("3000", "3000 Pa"),
                ("12", "1.2 Pa", "Pressure is force divided by area, not multiplied."),
                ("0003", "0.000 33 Pa", "That is area ÷ force. Turn it the other way up."),
            ],
        ),
        _ask(
            "knife",
            "Sharpen the knife",
            "Why does a sharp knife cut more easily than a blunt one?",
            "The same force on a much smaller area gives a much larger pressure.",
            [
                ("area", "Smaller area, so greater pressure"),
                (
                    "force",
                    "It pushes with more force",
                    "Your hand gives the same force. The area changes.",
                ),
                ("weight", "It is lighter", "Weight is not what cuts: pressure at the edge is."),
            ],
        ),
        _ask(
            "depth",
            "Dive into Lake Kivu",
            "How much extra pressure does the water exert 10 m below the surface of Lake Kivu? "
            "(Density of water 1000 kg/m³.)",
            "P = ρgh = 1000 × 9.8 × 10 = 98 000 Pa, on top of the atmosphere's pressure.",
            [
                ("98000", "98 000 Pa"),
                ("10000", "10 000 Pa", "You left out g."),
                ("980", "980 Pa", "Use the full depth of 10 m and density 1000 kg/m³."),
            ],
            hint="Use P = ρgh.",
        ),
        _ask(
            "dam",
            "Build a dam",
            "Why is a dam wall built much thicker at the bottom than at the top?",
            "Liquid pressure increases with depth, so the bottom of the wall is pushed hardest.",
            [
                ("depth", "Water pressure is greatest at the bottom"),
                (
                    "weight",
                    "To make the dam look strong",
                    "The shape follows the pressure, not looks.",
                ),
                (
                    "surface",
                    "Pressure is greatest at the surface",
                    "Pressure grows with depth: P = ρgh.",
                ),
            ],
        ),
    ],
    [
        _check(
            "shape",
            "Water pressure at the bottom of a container depends on:",
            [
                ("a", "depth and density"),
                ("b", "the shape of the container"),
                ("c", "the total volume"),
            ],
            "a",
            "P = ρgh: only depth, density and g matter.",
        ),
        _check(
            "direction",
            "At a point in a liquid, pressure acts:",
            [("a", "equally in all directions"), ("b", "only downwards"), ("c", "only sideways")],
            "a",
            "That is why water spurts out of holes in the side of a can.",
        ),
        _check(
            "lorry",
            "Why do heavy lorries have many wide tyres?",
            [
                ("a", "To spread the weight and lower the pressure"),
                ("b", "To increase the pressure on the road"),
                ("c", "To make them faster"),
            ],
            "a",
            "A bigger contact area means less pressure, so they sink less into soft ground.",
        ),
    ],
)

S2_MANOMETER = _lesson(
    "PHY-S2-05",
    "s2-manometer",
    "Measuring Gas and Liquid Pressure with a Manometer",
    "Read a U-tube manometer and use Hare's apparatus to compare liquids.",
    [
        "Read a manometer and calculate the gauge pressure of a gas.",
        "Use Hare's apparatus to find a relative density.",
        "Handle a mercury spill safely.",
    ],
    [
        _ask(
            "which-side",
            "Read the levels",
            "A water manometer is connected to the gas tap. The water is lower on the gas side and "
            "higher on the open side. What does this tell you?",
            "The gas pushes the water down harder than the air does: the gas pressure is greater "
            "than atmospheric pressure.",
            [
                ("greater", "The gas pressure is greater than atmospheric"),
                (
                    "less",
                    "The gas pressure is less than atmospheric",
                    "Lower pressure would let the water rise on the gas side.",
                ),
                ("equal", "They are equal", "Equal pressures give equal levels."),
            ],
        ),
        _ask(
            "gauge",
            "Work out the pressure",
            "The difference in water levels is 0.15 m. How much is the gas pressure above "
            "atmospheric pressure?",
            "Extra pressure = ρgh = 1000 × 9.8 × 0.15 = 1470 Pa.",
            [
                ("1470", "1470 Pa"),
                ("150", "150 Pa", "You left out g."),
                ("147", "14.7 Pa", "Use h in metres: 0.15 m."),
            ],
        ),
        _ask(
            "mercury",
            "Choose the liquid",
            "Why is mercury used to measure large pressures instead of water?",
            "Mercury is about 13.6 times denser than water, so the same pressure holds up a column "
            "13.6 times shorter.",
            [
                ("dense", "It is much denser, so the column stays short"),
                (
                    "cheap",
                    "It is cheaper",
                    "Mercury is expensive and toxic. It is used for its density.",
                ),
                ("light", "It is lighter than water", "Mercury is much heavier than water."),
            ],
        ),
        _ask(
            "hare",
            "Use Hare's apparatus",
            "In Hare's apparatus, water rises 12 cm and liquid X rises 15 cm in the other tube. What "
            "is the relative density of X?",
            "Both columns balance the same pressure difference, so ρX × 15 = ρwater × 12, and the "
            "relative density of X is 12 ÷ 15 = 0.8.",
            [
                ("08", "0.8"),
                (
                    "125",
                    "1.25",
                    "The less dense liquid rises higher. Divide the water height by X's height.",
                ),
                ("3", "3", "That is the difference in heights, not their ratio."),
            ],
            hint="The liquid that rises higher is the less dense one.",
        ),
        _ask(
            "spill",
            "A manometer breaks",
            "A mercury manometer cracks and silver drops spread on the bench. What do you do?",
            "Mercury vapour is poisonous. Keep people back, open windows, tell the teacher, and use "
            "the spill kit. Never touch it or sweep it.",
            [
                ("report", "Keep back, ventilate and call the teacher"),
                (
                    "hands",
                    "Pick up the drops with your fingers",
                    "Mercury passes through skin. Never touch it.",
                ),
                (
                    "sweep",
                    "Sweep it into the bin",
                    "Sweeping breaks it into tiny drops that give off more vapour.",
                ),
            ],
            safety=True,
        ),
    ],
    [
        _check(
            "absolute",
            "Gas pressure measured with an open manometer, written in full, is:",
            [
                ("a", "atmospheric pressure + ρgh"),
                ("b", "ρgh only"),
                ("c", "atmospheric pressure − ρgh"),
            ],
            "a",
            "The manometer shows the excess over the atmosphere, when the gas side is lower.",
        ),
        _check(
            "tube",
            "Does a wider manometer tube change the level difference?",
            [("a", "No"), ("b", "Yes, it doubles"), ("c", "Yes, it halves")],
            "a",
            "Pressure depends on height and density, not on the width of the tube.",
        ),
        _check(
            "use",
            "A manometer is used at a health centre to:",
            [
                ("a", "measure gas pressure in a cylinder line"),
                ("b", "measure mass"),
                ("c", "measure temperature"),
            ],
            "a",
            "Manometers measure pressure differences in gases and liquids.",
        ),
    ],
    safety_notes=["Mercury is toxic. Never touch it; tell your teacher at once if any spills."],
)

S2_PASCAL = _lesson(
    "PHY-S2-06",
    "s2-pascals-principle",
    "Pascal's Principle: The Hydraulic Car Lift",
    "Lift a car with a small push, and see why air in brake lines is dangerous.",
    [
        "State Pascal's principle.",
        "Calculate forces and distances in a hydraulic machine.",
        "Explain why air must be kept out of hydraulic brakes.",
    ],
    [
        _ask(
            "principle",
            "Press the piston",
            "You press the small piston of a sealed system full of oil. Where does the extra "
            "pressure go?",
            "Pressure applied to an enclosed liquid is passed on equally to every part of it: "
            "Pascal's principle.",
            [
                ("everywhere", "Equally to every part of the oil"),
                (
                    "below",
                    "Only straight below the piston",
                    "A liquid passes pressure in every direction.",
                ),
                (
                    "nowhere",
                    "Nowhere: oil absorbs it",
                    "Liquids hardly compress, so they pass the pressure on.",
                ),
            ],
        ),
        _ask(
            "small-piston",
            "Pressure under the small piston",
            "You push the small piston (area 0.002 m²) with 100 N. What pressure does that create "
            "in the oil?",
            "P = F ÷ A = 100 ÷ 0.002 = 50 000 Pa.",
            [
                ("50000", "50 000 Pa"),
                ("02", "0.2 Pa", "Pressure is force divided by area."),
                ("200", "200 Pa", "Check the division: 100 ÷ 0.002 = 50 000."),
            ],
        ),
        _ask(
            "large-piston",
            "Lift the car",
            "The large piston has an area of 0.2 m². What force does it push up with?",
            "The same 50 000 Pa acts on 0.2 m²: F = 50 000 × 0.2 = 10 000 N, a hundred times the "
            "push.",
            [
                ("10000", "10 000 N"),
                ("100", "100 N", "The pressure is the same, but the area is 100 times bigger."),
                ("1", "1 N", "A larger area gives a larger force."),
            ],
        ),
        _ask(
            "distance",
            "What is the catch?",
            "The small piston moves down 20 cm. How far does the large piston rise?",
            "The oil pushed out of the small cylinder fills the large one: 0.002 × 0.20 = 0.2 × d, "
            "so d = 0.002 m = 2 mm. A larger force over a shorter distance.",
            [
                ("2mm", "2 mm"),
                (
                    "20cm",
                    "20 cm",
                    "The large piston is 100 times wider, so it moves 100 times less.",
                ),
                ("20m", "20 m", "That would create energy from nothing."),
            ],
        ),
        _ask(
            "brakes",
            "A soft brake pedal",
            "The brake pedal of a car feels soft and sinks towards the floor. What do you do?",
            "Air in the brake fluid compresses instead of passing on the pressure, so the brakes may "
            "fail. The system must be bled before the car is driven.",
            [
                ("bleed", "Do not drive: have the air bled out of the brakes"),
                (
                    "drive",
                    "Drive carefully, it still brakes a little",
                    "Air compresses, so the brakes can fail when you need them most.",
                ),
                (
                    "pump",
                    "Add air to the brake system",
                    "Air is the problem: gases compress and do not pass pressure on well.",
                ),
            ],
            safety=True,
        ),
    ],
    [
        _check(
            "liquid",
            "Hydraulic machines use liquids, not gases, because liquids:",
            [("a", "hardly compress"), ("b", "are lighter"), ("c", "are cheaper")],
            "a",
            "An incompressible liquid passes on pressure at once.",
        ),
        _check(
            "advantage",
            "Pistons of area 0.01 m² and 0.5 m². What is the force multiplier?",
            [("a", "50"), ("b", "5"), ("c", "0.02")],
            "a",
            "Force ratio = area ratio = 0.5 ÷ 0.01 = 50.",
        ),
        _check(
            "example",
            "Which uses Pascal's principle?",
            [("a", "A car's hydraulic brakes"), ("b", "A drinking straw"), ("c", "A thermometer")],
            "a",
            "The pedal pressure is passed through brake fluid to every wheel.",
        ),
    ],
    safety_notes=["Never drive a vehicle whose brake pedal sinks or feels soft."],
)

S2_ARCHIMEDES = _lesson(
    "PHY-S2-07",
    "s2-archimedes-and-atmosphere",
    "Archimedes' Principle and Atmospheric Pressure",
    "Weigh a stone in water, float a boat on Lake Kivu and read a barometer in Kigali.",
    [
        "Use upthrust to find relative density.",
        "Apply the law of flotation.",
        "Explain how a barometer measures atmospheric pressure, and why it changes with altitude.",
    ],
    [
        _ask(
            "upthrust",
            "Weigh it in water",
            "A stone weighs 5.0 N in air and 3.0 N fully under water. What is the upthrust?",
            "Upthrust = apparent loss of weight = 5.0 − 3.0 = 2.0 N.",
            [
                ("2", "2.0 N"),
                ("8", "8.0 N", "Upthrust is the loss in weight: subtract."),
                ("3", "3.0 N", "3.0 N is what the balance reads in water, not the upthrust."),
            ],
        ),
        _ask(
            "relative-density",
            "How dense is it?",
            "What is the relative density of the stone?",
            "Relative density = weight in air ÷ loss of weight in water = 5.0 ÷ 2.0 = 2.5.",
            [
                ("25", "2.5"),
                (
                    "167",
                    "1.67",
                    "Divide by the loss of weight (2.0 N), not by the weight in water.",
                ),
                ("04", "0.4", "That is upside down. A stone that sinks is denser than water."),
            ],
            hint="Divide the weight in air by the loss of weight.",
        ),
        _ask(
            "float",
            "Float a boat",
            "A boat on Lake Kivu weighs 6000 N and floats at rest. What is the upthrust on it?",
            "A floating body displaces its own weight of liquid: upthrust = 6000 N.",
            [
                ("equal", "6000 N"),
                ("more", "More than 6000 N", "Then it would rise out of the water."),
                ("less", "Less than 6000 N", "Then it would sink."),
            ],
        ),
        _ask(
            "salt",
            "From lake to sea",
            "The same loaded boat sails from fresh water into salty sea water. What happens?",
            "Sea water is denser, so a smaller volume gives the same upthrust: the boat floats a "
            "little higher.",
            [
                ("higher", "It floats a little higher"),
                ("lower", "It sinks lower", "Denser water gives more upthrust per volume."),
                (
                    "same",
                    "No change at all",
                    "The upthrust is the same but the volume displaced is less.",
                ),
            ],
        ),
        _ask(
            "barometer",
            "Read the barometer in Kigali",
            "At sea level a mercury barometer reads about 76 cm. Kigali is about 1500 m higher. "
            "What would it read there?",
            "There is less air above you at altitude, so the pressure, and the mercury column, are "
            "lower: about 63 cm.",
            [
                ("63", "About 63 cm of mercury"),
                (
                    "76",
                    "76 cm of mercury",
                    "That is the sea-level value. Pressure falls with height.",
                ),
                (
                    "90",
                    "About 90 cm of mercury",
                    "Higher up there is less air above you, not more.",
                ),
            ],
        ),
        _ask(
            "water-barometer",
            "Why not water?",
            "Atmospheric pressure at sea level is about 101 000 Pa. How tall a water column would "
            "it hold up?",
            "h = P ÷ (ρg) = 101 000 ÷ (1000 × 9.8) ≈ 10.3 m: far too tall for a classroom.",
            [
                ("10", "About 10 m"),
                ("076", "0.76 m", "That is the mercury column. Water is 13.6 times less dense."),
                ("1", "About 1 m", "Use h = P ÷ (ρg)."),
            ],
        ),
    ],
    [
        _check(
            "principle",
            "Archimedes' principle says the upthrust equals:",
            [
                ("a", "the weight of fluid displaced"),
                ("b", "the weight of the body"),
                ("c", "the volume of the body"),
            ],
            "a",
            "For a floating body this happens to equal its own weight too.",
        ),
        _check(
            "straw",
            "You drink through a straw because:",
            [
                ("a", "the atmosphere pushes the drink up when you lower the pressure inside"),
                ("b", "your mouth pulls the liquid by suction force"),
                ("c", "the drink is lighter than air"),
            ],
            "a",
            "You lower the pressure in the straw and atmospheric pressure does the pushing.",
        ),
        _check(
            "submarine",
            "A submarine dives by:",
            [
                ("a", "taking water into its tanks"),
                ("b", "pumping air in"),
                ("c", "spinning faster"),
            ],
            "a",
            "More weight for the same upthrust makes it sink.",
        ),
    ],
)

S2_WORK = _lesson(
    "PHY-S2-08",
    "s2-work-power-energy",
    "Work, Power and Energy: Your Own Power",
    "Climb the stairs, time yourself and find your personal power, then check efficiency.",
    [
        "Calculate work done and power developed.",
        "Explain when a force does no work.",
        "Use the kilowatt-hour and calculate efficiency.",
    ],
    [
        _ask(
            "climb",
            "Climb the stairs",
            "A learner of mass 50 kg climbs stairs 6 m high. How much work is done against "
            "gravity?",
            "W = mgh = 50 × 9.8 × 6 = 2940 J.",
            [
                ("2940", "2940 J"),
                ("300", "300 J", "Mass is not weight: multiply by g to get the force."),
                ("29400", "29 400 J", "Check the multiplication: 50 × 9.8 × 6 = 2940."),
            ],
        ),
        _ask(
            "power",
            "Time it",
            "The climb took 7 s. What power did the learner develop?",
            "P = W ÷ t = 2940 ÷ 7 = 420 W.",
            [
                ("420", "420 W"),
                ("20580", "20 580 W", "Power is work divided by time, not multiplied."),
                ("0002", "0.0024 W", "That is time ÷ work. Turn it the other way up."),
            ],
        ),
        _ask(
            "wall",
            "Push a wall",
            "You push hard against a classroom wall for a minute. How much work do you do on the "
            "wall?",
            "Work needs movement in the direction of the force. The wall does not move, so no work "
            "is done on it, even though you get tired.",
            [
                ("zero", "None"),
                (
                    "lots",
                    "A lot, because I got tired",
                    "Your muscles use energy, but the wall does not move.",
                ),
                (
                    "some",
                    "It depends how hard I push",
                    "Without movement the work is zero, however hard you push.",
                ),
            ],
        ),
        _ask(
            "kwh",
            "Pay for the energy",
            "A 100 W lamp is left on for 10 hours. How much energy does it use?",
            "E = P × t = 0.1 kW × 10 h = 1 kWh (3.6 million joules), one unit on the bill.",
            [
                ("1kwh", "1 kWh"),
                ("1000kwh", "1000 kWh", "Change 100 W to 0.1 kW first."),
                ("10wh", "10 Wh", "100 W × 10 h = 1000 Wh = 1 kWh."),
            ],
        ),
        _ask(
            "efficiency",
            "How efficient is the motor?",
            "An electric motor takes in 500 J and lifts a load, giving it 350 J of potential energy. "
            "What is its efficiency?",
            "Efficiency = useful output ÷ input × 100% = 350 ÷ 500 × 100% = 70%. The rest becomes "
            "heat and sound.",
            [
                ("70", "70%"),
                (
                    "143",
                    "143%",
                    "No machine gives out more energy than it takes in. Divide output by input.",
                ),
                ("30", "30%", "30% is the energy wasted, not the useful part."),
            ],
        ),
    ],
    [
        _check(
            "unit",
            "One watt is:",
            [
                ("a", "one joule per second"),
                ("b", "one newton per metre"),
                ("c", "one joule per metre"),
            ],
            "a",
            "Power is the rate of doing work.",
        ),
        _check(
            "ke",
            "Kinetic energy of a 2 kg ball moving at 3 m/s:",
            [("a", "9 J"), ("b", "6 J"), ("c", "18 J")],
            "a",
            "KE = ½mv² = ½ × 2 × 3² = 9 J.",
        ),
        _check(
            "drag",
            "A 30 N force drags a box 4 m along the floor in the direction of the force. Work done:",
            [("a", "120 J"), ("b", "7.5 J"), ("c", "34 J")],
            "a",
            "W = F × d = 30 × 4 = 120 J.",
        ),
    ],
)

S2_CONSERVATION = _lesson(
    "PHY-S2-09",
    "s2-conservation-of-mechanical-energy",
    "Conservation of Mechanical Energy",
    "Follow the energy of a falling ball and a swinging pendulum from start to finish.",
    [
        "Calculate potential and kinetic energy.",
        "Apply conservation of mechanical energy to a falling body and a pendulum.",
        "Explain where the 'lost' energy goes in real motion.",
    ],
    [
        _ask(
            "pe",
            "Energy at the top",
            "A 0.5 kg ball is held 5 m above the ground. What is its gravitational potential "
            "energy?",
            "PE = mgh = 0.5 × 9.8 × 5 = 24.5 J.",
            [
                ("245", "24.5 J"),
                ("25", "2.5 J", "You left out g."),
                ("49", "49 J", "Check: 0.5 × 9.8 × 5 = 24.5."),
            ],
        ),
        _ask(
            "ke",
            "Energy at the bottom",
            "The ball is dropped. Ignoring air resistance, what is its kinetic energy just before it "
            "lands?",
            "Mechanical energy is conserved: all 24.5 J of potential energy has become kinetic "
            "energy.",
            [
                ("245", "24.5 J"),
                (
                    "0",
                    "0 J",
                    "At the bottom it is moving fastest, so its kinetic energy is greatest.",
                ),
                ("49", "49 J", "Energy is not created as it falls: it only changes form."),
            ],
        ),
        _ask(
            "speed",
            "How fast?",
            "How fast is it moving just before it lands?",
            "½mv² = mgh gives v = √(2gh) = √(2 × 9.8 × 5) = √98 ≈ 9.9 m/s. Mass cancels.",
            [
                ("99", "About 9.9 m/s"),
                ("98", "98 m/s", "98 is v². Take the square root."),
                ("49", "49 m/s", "Use v = √(2gh)."),
            ],
            hint="Set ½mv² equal to mgh.",
        ),
        _ask(
            "halfway",
            "Halfway down",
            "When the ball has fallen 2.5 m, how is its energy shared?",
            "It has lost half its height, so half the potential energy (12.25 J) is now kinetic. "
            "The total is still 24.5 J.",
            [
                ("half", "Half potential, half kinetic"),
                ("allke", "All kinetic", "It still has height, so some energy is still potential."),
                ("allpe", "All potential", "It is moving, so it has kinetic energy."),
            ],
        ),
        _ask(
            "pendulum",
            "Swing a pendulum",
            "Where is a swinging pendulum bob moving fastest?",
            "At the lowest point its potential energy is least, so its kinetic energy is greatest.",
            [
                ("bottom", "At the lowest point"),
                (
                    "ends",
                    "At the ends of the swing",
                    "At the ends it stops for an instant: kinetic energy is zero.",
                ),
                (
                    "same",
                    "It moves at the same speed everywhere",
                    "Energy changes between potential and kinetic.",
                ),
            ],
        ),
        _ask(
            "bounce",
            "Bounce lower",
            "A real ball bounces a little lower each time. Where does the energy go?",
            "It is not destroyed: it becomes heat in the ball and floor, and sound. The system is not "
            "isolated.",
            [
                ("heat", "Into heat and sound"),
                (
                    "destroyed",
                    "It is destroyed",
                    "Energy cannot be destroyed. It changes into other forms.",
                ),
                (
                    "stored",
                    "It is stored for the next bounce",
                    "Then each bounce would be as high as the last.",
                ),
            ],
        ),
    ],
    [
        _check(
            "law",
            "Conservation of mechanical energy holds when:",
            [
                ("a", "only gravity does work (no friction or air resistance)"),
                ("b", "the body is moving fast"),
                ("c", "always, in every situation"),
            ],
            "a",
            "Friction changes mechanical energy into heat.",
        ),
        _check(
            "roller",
            "A cart on a smooth track starts from rest 20 m high. Can it pass over a 25 m hill?",
            [("a", "No"), ("b", "Yes"), ("c", "Only if it is heavy")],
            "a",
            "It never has more energy than its starting 20 m of potential energy.",
        ),
        _check(
            "mass",
            "Two stones of different mass fall 5 m without air resistance. Their speeds at the "
            "bottom are:",
            [
                ("a", "the same"),
                ("b", "greater for the heavy one"),
                ("c", "greater for the light one"),
            ],
            "a",
            "v = √(2gh) does not depend on mass.",
        ),
    ],
)

S2_GAS_LAWS = _lesson(
    "PHY-S2-10",
    "s2-gas-laws",
    "Gas Laws: Squeeze, Heat and Pump",
    "Use Boyle's, Charles' and the pressure law on a syringe, a balloon and a moto tyre.",
    [
        "Apply Boyle's law, Charles' law and the pressure law.",
        "Use the kelvin scale in gas calculations.",
        "Explain gas behaviour with moving molecules, and handle pressurised cans safely.",
    ],
    [
        _ask(
            "boyle",
            "Squeeze the syringe",
            "Air in a sealed syringe has a volume of 200 cm³ at 100 kPa. It is pushed in slowly to "
            "50 cm³ at the same temperature. What is the new pressure?",
            "Boyle's law: p₁V₁ = p₂V₂, so p₂ = 100 × 200 ÷ 50 = 400 kPa.",
            [
                ("400", "400 kPa"),
                ("25", "25 kPa", "A smaller volume means a larger pressure, not a smaller one."),
                ("250", "250 kPa", "Use p₁V₁ = p₂V₂."),
            ],
        ),
        _ask(
            "charles",
            "Warm the gas",
            "A gas occupies 300 cm³ at 27 °C. At constant pressure it is heated to 127 °C. What is "
            "its new volume?",
            "Use kelvin: 27 °C = 300 K and 127 °C = 400 K. V₂ = 300 × 400 ÷ 300 = 400 cm³.",
            [
                ("400", "400 cm³"),
                ("1411", "1411 cm³", "Gas laws need kelvin temperatures, not degrees Celsius."),
                ("225", "225 cm³", "Volume goes up when the gas is heated."),
            ],
            hint="Add 273 to change degrees Celsius to kelvin.",
        ),
        _ask(
            "tyre",
            "A hot tyre",
            "A moto tyre is at 200 kPa at 17 °C. After a long ride in the sun it is at 46 °C. "
            "Assuming its volume stays the same, what is the pressure?",
            "Pressure law: p₂ = p₁ × T₂ ÷ T₁ = 200 × 319 ÷ 290 = 220 kPa.",
            [
                ("220", "220 kPa"),
                ("541", "541 kPa", "Use kelvin: 290 K and 319 K."),
                ("182", "182 kPa", "Pressure rises when the gas is heated."),
            ],
        ),
        _ask(
            "absolute-zero",
            "The coldest temperature",
            "At what temperature would an ideal gas have zero pressure?",
            "Absolute zero: 0 K, which is −273 °C.",
            [
                ("m273", "−273 °C"),
                (
                    "0",
                    "0 °C",
                    "Gases still have pressure at 0 °C: water freezes there, gases do not stop.",
                ),
                (
                    "m100",
                    "−100 °C",
                    "Extend the pressure-temperature graph: it meets zero at −273 °C.",
                ),
            ],
        ),
        _ask(
            "aerosol",
            "An empty spray can",
            "An 'empty' insect-spray can still holds some gas. How do you get rid of it?",
            "Heating a sealed can raises the pressure of the gas inside until it bursts. Never burn "
            "it or leave it in the sun.",
            [
                ("bin", "Put it in the rubbish, away from heat"),
                (
                    "fire",
                    "Throw it on the cooking fire",
                    "Heat raises the pressure at constant volume until the can explodes.",
                ),
                (
                    "puncture",
                    "Puncture it near the stove",
                    "The gas inside is often flammable, and the can can burst.",
                ),
            ],
            safety=True,
        ),
        _ask(
            "molecules",
            "Why does pressure rise?",
            "Why does heating a gas in a closed container raise its pressure?",
            "The molecules move faster, so they hit the walls more often and harder.",
            [
                ("faster", "Molecules move faster and hit the walls harder and more often"),
                ("bigger", "Molecules grow bigger", "Molecules do not change size when heated."),
                (
                    "more",
                    "More molecules are made",
                    "The number of molecules in a sealed container stays the same.",
                ),
            ],
        ),
    ],
    [
        _check(
            "constant",
            "In Boyle's law, what is kept constant?",
            [("a", "Temperature and amount of gas"), ("b", "Pressure"), ("c", "Volume")],
            "a",
            "pV = constant only at constant temperature for a fixed mass of gas.",
        ),
        _check(
            "graph",
            "For Boyle's law, which graph is a straight line through the origin?",
            [("a", "p against 1/V"), ("b", "p against V"), ("c", "V against T in °C")],
            "a",
            "p is proportional to 1/V.",
        ),
        _check(
            "ideal",
            "The ideal gas equation is:",
            [("a", "pV = nRT"), ("b", "p = ρgh"), ("c", "V = IR")],
            "a",
            "It combines all three gas laws.",
        ),
    ],
    safety_notes=["Never heat, burn or puncture a pressurised can."],
)

S2_MAGNETISM = _lesson(
    "PHY-S2-11",
    "s2-magnetization",
    "Making and Unmaking Magnets",
    "Magnetise a steel bar, pick the right core for an electromagnet and store magnets well.",
    [
        "Explain magnetism using domains.",
        "Describe methods of magnetising and demagnetising.",
        "Choose soft or hard magnetic materials for a job.",
    ],
    [
        _ask(
            "domains",
            "Inside the iron",
            "An iron nail is not magnetised. What are its magnetic domains doing?",
            "Each domain is a tiny magnet, but they point in random directions, so their effects "
            "cancel.",
            [
                ("random", "Pointing in random directions"),
                ("none", "There are no domains", "Iron is magnetic because it has domains."),
                ("aligned", "All pointing the same way", "That would make it a magnet."),
            ],
        ),
        _ask(
            "stroke",
            "Stroke the bar",
            "You magnetise a steel needle by stroking it with one pole of a magnet. How?",
            "Stroke in one direction only, lifting the magnet well away between strokes, so the "
            "domains line up one way.",
            [
                ("one-way", "Stroke one way, lifting the magnet away each time"),
                (
                    "back-forth",
                    "Rub back and forth quickly",
                    "Rubbing both ways turns the domains one way, then the other.",
                ),
                ("tap", "Tap the needle on the magnet", "Tapping does not line up the domains."),
            ],
        ),
        _ask(
            "electric",
            "Use a coil",
            "You place a steel bar inside a coil (solenoid). Which current magnetises it?",
            "A steady direct current gives a field in one direction, which lines up the domains.",
            [
                ("dc", "Direct current (d.c.)"),
                (
                    "ac",
                    "Alternating current (a.c.)",
                    "a.c. keeps reversing, so it is used to demagnetise.",
                ),
                ("none", "No current", "With no current the coil makes no magnetic field."),
            ],
        ),
        _ask(
            "demagnetise",
            "Remove the magnetism",
            "Which of these demagnetises a magnet?",
            "Pulling it slowly out of a coil carrying a.c., far away, leaves the domains jumbled. "
            "Strong heating or hammering also works.",
            [
                ("ac-coil", "Pull it slowly out of a coil carrying a.c."),
                ("dc-coil", "Leave it in a coil carrying d.c.", "That magnetises it."),
                ("fridge", "Keep it in a fridge", "Cooling does not remove magnetism."),
            ],
        ),
        _ask(
            "core",
            "Choose the core",
            "An electromagnet for a scrap-yard crane must drop its load when the current is switched "
            "off. Which core?",
            "Soft iron is easy to magnetise and loses its magnetism at once when the current stops.",
            [
                ("soft-iron", "Soft iron"),
                ("steel", "Steel", "Steel keeps its magnetism, so the scrap would stay stuck."),
                ("copper", "Copper", "Copper is not magnetic."),
            ],
        ),
        _ask(
            "store",
            "Store the magnets",
            "How should bar magnets be stored so they stay strong?",
            "In pairs, opposite poles side by side, with soft-iron keepers across the ends to "
            "complete the loop.",
            [
                ("keepers", "In pairs, opposite poles together, with keepers"),
                ("same", "Like poles together", "Like poles weaken each other over time."),
                (
                    "drop",
                    "Loose in a drawer where they knock together",
                    "Knocks jumble the domains and weaken them.",
                ),
            ],
        ),
    ],
    [
        _check(
            "test",
            "The only sure test that a bar is a magnet is:",
            [("a", "repulsion"), ("b", "attraction"), ("c", "its colour")],
            "a",
            "Any iron is attracted, but only a magnet can repel another magnet.",
        ),
        _check(
            "saturation",
            "A magnet that cannot be made any stronger has:",
            [("a", "all domains lined up"), ("b", "no domains"), ("c", "random domains")],
            "a",
            "That is magnetic saturation.",
        ),
        _check(
            "hard",
            "Permanent magnets are made from:",
            [
                ("a", "hard magnetic materials such as steel"),
                ("b", "soft iron"),
                ("c", "aluminium"),
            ],
            "a",
            "Hard materials keep their magnetism.",
        ),
    ],
)

S2_ELECTROSTATICS = _lesson(
    "PHY-S2-12",
    "s2-applications-of-electrostatics",
    "Static Electricity at Work, and Lightning Safety",
    "Charge objects, draw field lines and see how static is used, and how to stay safe in storms.",
    [
        "Explain charging by rubbing and the shape of electric field lines.",
        "Describe how charge spreads on a conductor and how a Van de Graaff generator works.",
        "Describe uses of electrostatics and how to stay safe from lightning.",
    ],
    [
        _ask(
            "rub",
            "Comb your hair",
            "A plastic comb is pulled through dry hair and becomes negatively charged. What moved?",
            "Electrons moved from the hair to the comb. Only electrons move when you charge by "
            "rubbing.",
            [
                ("electrons", "Electrons moved from hair to comb"),
                (
                    "protons",
                    "Protons moved from comb to hair",
                    "Protons stay in the nucleus. Electrons move.",
                ),
                ("made", "Charge was created", "Charge is moved, never created."),
            ],
        ),
        _ask(
            "field-lines",
            "Draw the field",
            "Which is true of electric field lines?",
            "They start on positive charges, end on negative charges and never cross.",
            [
                ("pos-neg", "They go from positive to negative and never cross"),
                (
                    "neg-pos",
                    "They go from negative to positive",
                    "By agreement they point the way a positive charge is pushed.",
                ),
                (
                    "cross",
                    "They often cross each other",
                    "At any point the field has one direction, so lines cannot cross.",
                ),
            ],
        ),
        _ask(
            "points",
            "Where does charge gather?",
            "A pear-shaped metal conductor is charged. Where is the charge most concentrated?",
            "Charge gathers most densely at the sharpest part, which is why lightning conductors are "
            "pointed.",
            [
                ("sharp", "At the sharp, narrow end"),
                (
                    "flat",
                    "At the broad, round end",
                    "Charge density is highest where the surface curves most sharply.",
                ),
                (
                    "inside",
                    "Inside the metal",
                    "On a conductor, charge sits on the outside surface.",
                ),
            ],
        ),
        _ask(
            "precipitator",
            "Clean a chimney",
            "How does an electrostatic precipitator clean the smoke from a factory chimney?",
            "It charges the smoke particles, then attracts them to plates of opposite charge, where "
            "they are collected.",
            [
                ("charge", "It charges the particles and collects them on charged plates"),
                (
                    "water",
                    "It washes the smoke with water",
                    "That is a scrubber, not a precipitator.",
                ),
                ("heat", "It burns the particles", "Precipitators use electric forces, not heat."),
            ],
        ),
        _ask(
            "van-de-graaff",
            "Use the Van de Graaff",
            "The Van de Graaff dome is charged and the lesson is over. What do you do?",
            "Discharge the dome with the earthed discharge wand before anyone touches it. A shock "
            "can be painful, and dangerous for anyone with a heart pacemaker.",
            [
                ("wand", "Discharge it with the earthed wand first"),
                (
                    "touch",
                    "Touch the dome with your hand to discharge it",
                    "The spark can hurt, and is dangerous for people with heart pacemakers.",
                ),
                (
                    "leave",
                    "Leave it charged for the next class",
                    "A charged dome can give an unexpected shock.",
                ),
            ],
            safety=True,
        ),
        _ask(
            "lightning",
            "A storm over the field",
            "You are playing football on an open field when thunder starts. What is safest?",
            "Go into a building or a closed car straight away. If you cannot, crouch low on your "
            "feet away from tall objects. Never shelter under a lone tree.",
            [
                ("inside", "Go into a building or closed car at once"),
                (
                    "tree",
                    "Shelter under the tallest tree",
                    "Lightning strikes tall objects. Under a lone tree is one of the most dangerous places.",
                ),
                (
                    "finish",
                    "Finish the match: lightning is far away",
                    "If you can hear thunder, you are close enough to be struck.",
                ),
            ],
            safety=True,
        ),
    ],
    [
        _check(
            "like",
            "Two negatively charged balloons:",
            [("a", "repel"), ("b", "attract"), ("c", "do nothing")],
            "a",
            "Like charges repel; unlike charges attract.",
        ),
        _check(
            "use",
            "Which machine uses static electricity?",
            [("a", "A photocopier"), ("b", "A bicycle dynamo"), ("c", "A kettle")],
            "a",
            "Charged toner sticks to charged parts of the drum.",
        ),
        _check(
            "potential",
            "Electric potential difference is measured in:",
            [("a", "volts"), ("b", "coulombs"), ("c", "amperes")],
            "a",
            "One volt is one joule per coulomb.",
        ),
    ],
    safety_notes=[
        "When thunder roars, go indoors. Never shelter under a lone tree.",
        "Discharge a Van de Graaff dome with the earthed wand.",
    ],
)

S2_RESISTORS = _lesson(
    "PHY-S2-13",
    "s2-arrangement-of-resistors",
    "Resistors in Series and Parallel",
    "Build circuits, use Ohm's law and see why house lamps are wired in parallel.",
    [
        "Apply Ohm's law.",
        "Find the combined resistance of resistors in series and in parallel.",
        "Calculate potential difference and electrical power.",
    ],
    [
        _ask(
            "ohm",
            "Ohm's law",
            "A 12 V battery is connected across a 4 Ω resistor. What current flows?",
            "I = V ÷ R = 12 ÷ 4 = 3 A.",
            [
                ("3", "3 A"),
                ("48", "48 A", "Current is voltage divided by resistance."),
                ("033", "0.33 A", "That is R ÷ V. Turn it the other way up."),
            ],
        ),
        _ask(
            "series",
            "In series",
            "Resistors of 2 Ω, 4 Ω and 6 Ω are joined end to end. What is the total resistance?",
            "In series the resistances add: 2 + 4 + 6 = 12 Ω.",
            [
                ("12", "12 Ω"),
                ("109", "1.09 Ω", "That is the parallel rule. In series, just add."),
                ("4", "4 Ω", "That is the average. In series, add them all."),
            ],
        ),
        _ask(
            "parallel",
            "In parallel",
            "A 6 Ω and a 3 Ω resistor are connected side by side (in parallel). What is the combined "
            "resistance?",
            "1/R = 1/6 + 1/3 = 1/2, so R = 2 Ω. In parallel the total is less than the smallest "
            "resistor.",
            [
                ("2", "2 Ω"),
                ("9", "9 Ω", "That is the series rule."),
                ("45", "4.5 Ω", "In parallel the total is smaller than either resistor."),
            ],
            hint="Use 1/R = 1/R₁ + 1/R₂, or product ÷ sum.",
        ),
        _ask(
            "divider",
            "Share the voltage",
            "A 2 Ω and a 4 Ω resistor are in series with a 12 V battery. What is the potential "
            "difference across the 4 Ω resistor?",
            "Total 6 Ω, so I = 12 ÷ 6 = 2 A. Across 4 Ω: V = IR = 2 × 4 = 8 V.",
            [
                ("8", "8 V"),
                ("4", "4 V", "That is across the 2 Ω resistor."),
                ("12", "12 V", "In series the 12 V is shared between the resistors."),
            ],
        ),
        _ask(
            "power",
            "Power of a kettle",
            "A kettle draws 10 A from the 230 V mains. What is its power?",
            "P = VI = 230 × 10 = 2300 W.",
            [
                ("2300", "2300 W"),
                ("23", "23 W", "Power is voltage times current."),
                ("240", "240 W", "Multiply, do not add."),
            ],
        ),
        _ask(
            "house",
            "Wire a house",
            "Why are the lamps in a house wired in parallel?",
            "Each lamp gets the full mains voltage and has its own switch, and if one fails the "
            "others stay on.",
            [
                ("parallel", "Each gets full voltage and works on its own"),
                ("cheap", "It uses less wire", "Parallel wiring usually uses more wire."),
                (
                    "one-switch",
                    "So that one switch turns all of them off",
                    "That is a feature of series wiring, which is not used for house lamps.",
                ),
            ],
        ),
    ],
    [
        _check(
            "meters",
            "An ammeter is connected:",
            [("a", "in series"), ("b", "in parallel"), ("c", "either way")],
            "a",
            "The current must flow through it. A voltmeter goes in parallel.",
        ),
        _check(
            "heating",
            "Which uses the heating effect of a current?",
            [("a", "An electric iron"), ("b", "An electric bell"), ("c", "Electroplating")],
            "a",
            "A bell uses the magnetic effect; electroplating uses the chemical effect.",
        ),
        _check(
            "energy",
            "A 1000 W heater runs for 2 hours. Energy used:",
            [("a", "2 kWh"), ("b", "500 kWh"), ("c", "2000 kWh")],
            "a",
            "1 kW × 2 h = 2 kWh.",
        ),
    ],
    safety_notes=["Practise with low-voltage cells only. Never experiment with mains sockets."],
)

S2_MIRRORS = _lesson(
    "PHY-S2-14",
    "s2-curved-mirrors",
    "Curved Mirrors: Images You Can Calculate",
    "Locate images in concave and convex mirrors and choose the right mirror for a job.",
    [
        "Use the mirror and magnification equations.",
        "Describe the image formed by concave and convex mirrors.",
        "Explain the uses of curved mirrors, and their dangers in sunlight.",
    ],
    [
        _ask(
            "image",
            "Find the image",
            "An object is 30 cm in front of a concave mirror of focal length 10 cm. Where is the "
            "image?",
            "1/f = 1/u + 1/v gives 1/v = 1/10 − 1/30 = 2/30, so v = 15 cm: a real image 15 cm in "
            "front of the mirror.",
            [
                ("15", "15 cm in front of the mirror (real)"),
                ("75", "7.5 cm in front of the mirror", "Subtract 1/30 from 1/10; do not add."),
                (
                    "20",
                    "20 cm behind the mirror",
                    "Subtracting distances does not work: use 1/f = 1/u + 1/v.",
                ),
            ],
            hint="1/v = 1/f − 1/u.",
        ),
        _ask(
            "magnification",
            "How big is it?",
            "Describe that image.",
            "m = v ÷ u = 15 ÷ 30 = 0.5: real, inverted and half the size of the object.",
            [
                ("half", "Inverted, half the size"),
                (
                    "double",
                    "Upright, twice the size",
                    "An object beyond C gives a smaller, inverted image.",
                ),
                (
                    "same",
                    "Inverted, the same size",
                    "Same size only happens when the object is at C (20 cm here).",
                ),
            ],
        ),
        _ask(
            "close",
            "A make-up mirror",
            "The object is moved to 5 cm from the same mirror, inside the focus. What image do you "
            "see?",
            "1/v = 1/10 − 1/5 = −1/10, so v is 10 cm behind the mirror: virtual, upright and twice "
            "the size. That is how a make-up or shaving mirror works.",
            [
                ("virtual", "Virtual, upright and magnified"),
                (
                    "real",
                    "Real and inverted",
                    "Inside the focus the reflected rays spread out: the image is virtual.",
                ),
                (
                    "none",
                    "No image at all",
                    "There is no image only when the object is exactly at F.",
                ),
            ],
        ),
        _ask(
            "convex",
            "Choose the side mirror",
            "Which mirror is used as a vehicle's side mirror, and why?",
            "A convex mirror gives a small, upright image of a wide area behind you.",
            [
                ("convex", "Convex: it shows a wide field of view"),
                (
                    "concave",
                    "Concave: it magnifies",
                    "A concave mirror gives inverted images of distant things.",
                ),
                ("plane", "Plane: it does not distort", "A plane mirror shows a narrower view."),
            ],
        ),
        _ask(
            "headlamp",
            "Aim the headlamp",
            "Where is the bulb placed in a headlamp's concave reflector to give a strong parallel "
            "beam?",
            "Light from the principal focus reflects off a concave mirror parallel to the axis.",
            [
                ("focus", "At the principal focus"),
                (
                    "centre",
                    "At the centre of curvature",
                    "Light from C comes straight back through C.",
                ),
                ("surface", "Touching the mirror", "The beam would spread out in all directions."),
            ],
        ),
        _ask(
            "sun",
            "A mirror left in the sun",
            "A concave mirror is left on a sunny windowsill near papers. What should you do?",
            "A concave mirror focuses sunlight to a hot point that can start a fire. Cover it or put "
            "it away from the sun.",
            [
                ("cover", "Put it away or cover it"),
                (
                    "leave",
                    "Leave it, mirrors only reflect",
                    "It focuses sunlight into a hot spot that can set paper alight.",
                ),
                (
                    "look",
                    "Look into it to check the focus",
                    "Never look at sunlight reflected by a concave mirror: it can burn the eye.",
                ),
            ],
            safety=True,
        ),
    ],
    [
        _check(
            "focal",
            "A curved mirror has a radius of curvature of 40 cm. Its focal length is:",
            [("a", "20 cm"), ("b", "40 cm"), ("c", "80 cm")],
            "a",
            "f = R ÷ 2.",
        ),
        _check(
            "convex-image",
            "A convex mirror always forms an image that is:",
            [("a", "virtual, upright and smaller"), ("b", "real and inverted"), ("c", "magnified")],
            "a",
            "Whatever the object distance.",
        ),
        _check(
            "ray",
            "A ray through the centre of curvature is reflected:",
            [("a", "back along its own path"), ("b", "parallel to the axis"), ("c", "through F")],
            "a",
            "It meets the mirror at right angles.",
        ),
    ],
    safety_notes=["A concave mirror can focus sunlight hot enough to start a fire."],
)

S2_ELECTRONICS = _lesson(
    "PHY-S2-15",
    "s2-basic-electronic-components",
    "Basic Electronic Components",
    "Choose and use diodes, LEDs, LDRs, thermistors and capacitors, and read I–V graphs.",
    [
        "Describe what common electronic components do.",
        "Interpret current-voltage characteristics.",
        "Calculate a protective resistor and handle capacitors safely.",
    ],
    [
        _ask(
            "diode",
            "One way only",
            "Which component lets current flow in one direction only?",
            "A diode conducts when forward biased and blocks current when reversed.",
            [
                ("diode", "A diode"),
                ("resistor", "A resistor", "A resistor conducts equally both ways."),
                (
                    "capacitor",
                    "A capacitor",
                    "A capacitor stores charge; it does not pass steady current.",
                ),
            ],
        ),
        _ask(
            "led",
            "Protect the LED",
            "An LED needs 2 V and 20 mA. It is run from a 5 V supply. What series resistor do you "
            "need?",
            "The resistor takes the other 3 V at 0.02 A: R = 3 ÷ 0.02 = 150 Ω.",
            [
                ("150", "150 Ω"),
                ("250", "250 Ω", "5 V ÷ 0.02 A ignores the 2 V across the LED."),
                ("100", "100 Ω", "The resistor drops 5 − 2 = 3 V, not 2 V."),
                (
                    "none",
                    "No resistor",
                    "Without it the current is too large and the LED burns out.",
                ),
            ],
            hint="The resistor takes whatever voltage the LED does not.",
        ),
        _ask(
            "iv",
            "Read the graph",
            "A component's current-voltage graph is a straight line through the origin. What is it?",
            "A straight line through the origin means a constant resistance: an ohmic resistor at "
            "steady temperature.",
            [
                ("resistor", "A fixed resistor"),
                (
                    "diode",
                    "A diode",
                    "A diode passes almost no current until a forward voltage is reached.",
                ),
                (
                    "lamp",
                    "A filament lamp",
                    "A lamp's graph curves because its resistance rises as it heats up.",
                ),
            ],
        ),
        _ask(
            "ldr",
            "Automatic street light",
            "A street light must switch on by itself at dusk. Which sensor do you use?",
            "A light-dependent resistor (LDR): its resistance rises as it gets darker.",
            [
                ("ldr", "A light-dependent resistor (LDR)"),
                ("thermistor", "A thermistor", "A thermistor senses temperature, not light."),
                (
                    "diode",
                    "An ordinary diode",
                    "An ordinary diode does not respond to light levels.",
                ),
            ],
        ),
        _ask(
            "thermistor",
            "A fire alarm",
            "A fire alarm needs a sensor whose resistance falls as it gets hot. Which?",
            "An NTC thermistor's resistance falls as its temperature rises.",
            [
                ("thermistor", "A thermistor"),
                ("ldr", "An LDR", "An LDR responds to light."),
                (
                    "capacitor",
                    "A capacitor",
                    "A capacitor stores charge; it is not a temperature sensor.",
                ),
            ],
        ),
        _ask(
            "capacitor",
            "Inside an old power supply",
            "You open an old radio's power supply (unplugged) and see a large capacitor. What do you "
            "do?",
            "A large capacitor can stay charged after the plug is out. Let a trained person "
            "discharge it safely before anyone touches it.",
            [
                ("wait", "Do not touch it: have it discharged safely first"),
                (
                    "touch",
                    "Touch its terminals: it is unplugged",
                    "A charged capacitor can give a painful shock even when unplugged.",
                ),
                (
                    "short",
                    "Short it with a screwdriver",
                    "A dead short can make a large spark and damage the capacitor and the tool.",
                ),
            ],
            safety=True,
        ),
    ],
    [
        _check(
            "transistor",
            "A transistor can be used as:",
            [("a", "a switch or an amplifier"), ("b", "a light source"), ("c", "a battery")],
            "a",
            "A small base current controls a larger collector current.",
        ),
        _check(
            "rheostat",
            "A variable resistor (rheostat) is used to:",
            [
                ("a", "change the current in a circuit"),
                ("b", "store charge"),
                ("c", "let current flow one way"),
            ],
            "a",
            "Changing its resistance changes the current.",
        ),
        _check(
            "forward",
            "A diode conducts when it is:",
            [("a", "forward biased"), ("b", "reverse biased"), ("c", "disconnected")],
            "a",
            "Reverse biased, it blocks the current.",
        ),
    ],
    safety_notes=["Large capacitors can stay charged after a device is unplugged."],
)

# =============================================================================================
# Senior 4
# =============================================================================================

S4_LENSES = _lesson(
    "PHY-S4-01",
    "s4-thin-lenses",
    "Thin Lenses: Images, Power and Dispersion",
    "Locate images with the lens formula, find a lens's power and split white light with a prism.",
    [
        "Use the lens formula and magnification.",
        "Describe images formed by converging and diverging lenses.",
        "Combine lenses and explain dispersion by a prism.",
    ],
    [
        _ask(
            "image",
            "Find the image",
            "An object is 15 cm from a converging lens of focal length 10 cm. Where is the image?",
            "1/v = 1/10 − 1/15 = 1/30, so v = 30 cm on the other side of the lens: a real image.",
            [
                ("30", "30 cm behind the lens (real)"),
                ("6", "6 cm behind the lens", "Subtract 1/15 from 1/10; do not add."),
                (
                    "5",
                    "5 cm in front of the lens",
                    "Use 1/f = 1/u + 1/v, not a difference of distances.",
                ),
            ],
            hint="1/v = 1/f − 1/u.",
        ),
        _ask(
            "magnification",
            "Describe it",
            "What is the image like?",
            "m = v ÷ u = 30 ÷ 15 = 2: real, inverted and twice the size, as in a projector.",
            [
                ("double", "Real, inverted, twice the size"),
                ("half", "Real, inverted, half the size", "m = v ÷ u = 30 ÷ 15 = 2."),
                ("upright", "Virtual and upright", "The object is beyond F, so the image is real."),
            ],
        ),
        _ask(
            "magnifier",
            "A magnifying glass",
            "The object is moved to 5 cm from the same lens, inside the focus. What image do you "
            "get?",
            "Inside F the rays leave the lens spreading out: the image is virtual, upright and "
            "magnified, on the same side as the object.",
            [
                ("virtual", "Virtual, upright and magnified"),
                ("real", "Real and inverted", "Real images need the object beyond F."),
                (
                    "smaller",
                    "Virtual and smaller",
                    "A converging lens magnifies an object inside F.",
                ),
            ],
        ),
        _ask(
            "power",
            "Power of a lens",
            "An optician's lens is converging with a focal length of 25 cm. What is its power?",
            "P = 1 ÷ f (in metres) = 1 ÷ 0.25 = +4 D.",
            [
                ("4", "+4 D"),
                ("025", "0.25 D", "Power is 1 divided by the focal length."),
                ("004", "0.04 D", "Use the focal length in metres: 0.25 m."),
                ("m4", "−4 D", "Converging lenses have positive power."),
            ],
        ),
        _ask(
            "combine",
            "Lenses in contact",
            "A +5 D lens is placed in contact with a −2 D lens. What is the focal length of the "
            "pair?",
            "Powers add: +5 − 2 = +3 D, so f = 1 ÷ 3 ≈ 0.33 m (33 cm), converging.",
            [
                ("33", "About 33 cm, converging"),
                ("7", "+7 D, about 14 cm", "The diverging lens has negative power: subtract it."),
                ("3", "3 cm", "+3 D means f = 1/3 m, not 3 cm."),
            ],
        ),
        _ask(
            "prism",
            "Split white light",
            "White light passes through a glass prism. Which colour is bent the most?",
            "Violet has the shortest wavelength and the highest refractive index in glass, so it is "
            "deviated most; red least.",
            [
                ("violet", "Violet"),
                ("red", "Red", "Red is bent the least."),
                ("same", "All colours equally", "Then there would be no spectrum."),
            ],
        ),
    ],
    [
        _check(
            "diverging",
            "A diverging lens always gives an image that is:",
            [("a", "virtual, upright and smaller"), ("b", "real and inverted"), ("c", "magnified")],
            "a",
            "Whatever the object distance.",
        ),
        _check(
            "centre",
            "A ray through the optical centre of a thin lens:",
            [("a", "goes straight on"), ("b", "passes through F"), ("c", "is reflected back")],
            "a",
            "Near the centre the two faces are almost parallel.",
        ),
        _check(
            "rainbow",
            "A rainbow is formed by:",
            [
                ("a", "dispersion of sunlight in raindrops"),
                ("b", "reflection from clouds"),
                ("c", "dust"),
            ],
            "a",
            "Drops refract, disperse and reflect sunlight.",
        ),
    ],
)

S4_INSTRUMENTS = _lesson(
    "PHY-S4-02",
    "s4-optical-instruments",
    "Optical Instruments: Eye, Camera, Microscope, Telescope",
    "Correct sight problems, focus a camera, and find the magnification of instruments.",
    [
        "Explain short and long sight and how lenses correct them.",
        "Describe how a camera and a projector form images.",
        "Calculate the magnifying power of a magnifier, microscope and telescope.",
    ],
    [
        _ask(
            "short-sight",
            "Blurry board",
            "A learner sees a book clearly but the board is blurred. Which lens corrects this?",
            "Short sight: distant images form in front of the retina. A diverging lens spreads the "
            "rays a little so they focus on the retina.",
            [
                ("diverging", "A diverging (concave) lens"),
                ("converging", "A converging (convex) lens", "That corrects long sight."),
                ("none", "No lens can help", "Spectacles correct short sight well."),
            ],
        ),
        _ask(
            "camera",
            "Focus the camera",
            "A camera focused on a distant hill is turned to a nearby flower. How do you focus?",
            "A nearer object forms its image further behind the lens, so move the lens away from the "
            "sensor.",
            [
                ("away", "Move the lens further from the sensor"),
                (
                    "closer",
                    "Move the lens closer to the sensor",
                    "That focuses on more distant objects.",
                ),
                ("aperture", "Only open the aperture", "The aperture sets brightness, not focus."),
            ],
        ),
        _ask(
            "projector",
            "Load the projector",
            "A slide projector forms a real, inverted image on the screen. How do you put the slide "
            "in?",
            "Put it in upside down, so the inverted image on the screen is the right way up.",
            [
                ("upside-down", "Upside down"),
                (
                    "upright",
                    "The right way up",
                    "Then the picture on the screen would be upside down.",
                ),
                (
                    "sideways",
                    "Sideways",
                    "The lens inverts the image top to bottom and left to right.",
                ),
            ],
        ),
        _ask(
            "magnifier",
            "Use a magnifier",
            "A magnifying glass has a focal length of 5 cm. The image is formed at the near point "
            "(25 cm). What is the magnifying power?",
            "M = 1 + D ÷ f = 1 + 25 ÷ 5 = 6.",
            [
                ("6", "6"),
                ("5", "5", "D ÷ f is for an image at infinity. At the near point add 1."),
                ("02", "0.2", "Divide 25 by 5, not 5 by 25."),
            ],
        ),
        _ask(
            "microscope",
            "Compound microscope",
            "A microscope's objective magnifies 10 times and its eyepiece 5 times. What is the total "
            "magnification?",
            "Magnifications multiply: 10 × 5 = 50.",
            [
                ("50", "50"),
                ("15", "15", "Multiply the magnifications; do not add."),
                ("2", "2", "Multiply the magnifications; do not divide."),
            ],
        ),
        _ask(
            "telescope",
            "Look at the Moon",
            "An astronomical telescope in normal adjustment has an objective of focal length 100 cm "
            "and an eyepiece of 5 cm. What is its magnifying power?",
            "M = f_o ÷ f_e = 100 ÷ 5 = 20. The tube is f_o + f_e = 105 cm long.",
            [
                ("20", "20"),
                ("105", "105", "105 cm is the length of the tube, not the magnification."),
                ("005", "0.05", "Divide the objective by the eyepiece focal length."),
            ],
        ),
        _ask(
            "sun",
            "Point it at the Sun?",
            "A friend wants to look at the Sun through the telescope. What do you say?",
            "Never. The telescope concentrates sunlight and can blind in an instant. Project the "
            "image onto white card instead.",
            [
                ("never", "Never look at the Sun through it: project onto card"),
                (
                    "sunglasses",
                    "Fine, if you wear sunglasses",
                    "Sunglasses do not protect against sunlight focused by a telescope.",
                ),
                (
                    "quick",
                    "Fine, for a quick look",
                    "Even a moment can permanently damage the eye.",
                ),
            ],
            safety=True,
        ),
    ],
    [
        _check(
            "long-sight",
            "Long sight is corrected with:",
            [("a", "a converging lens"), ("b", "a diverging lens"), ("c", "a plane mirror")],
            "a",
            "The eye cannot bend the light from near objects enough on its own.",
        ),
        _check(
            "retina",
            "In the eye, the image forms on:",
            [("a", "the retina"), ("b", "the cornea"), ("c", "the iris")],
            "a",
            "Real and inverted; the brain turns it the right way up.",
        ),
        _check(
            "objective",
            "A telescope's objective has a long focal length so that:",
            [
                ("a", "the magnification f_o ÷ f_e is large"),
                ("b", "it is light"),
                ("c", "it is cheap"),
            ],
            "a",
            "A long objective and a short eyepiece give high magnification.",
        ),
    ],
    safety_notes=["Never look at the Sun through any optical instrument."],
)

S4_MOMENTS = _lesson(
    "PHY-S4-03",
    "s4-moments-and-equilibrium",
    "Moments and Equilibrium",
    "Turn a spanner, balance a see-saw and a metre rule, and load a pickup so it will not tip.",
    [
        "Calculate the moment of a force.",
        "Apply the principle of moments and the conditions for equilibrium.",
        "Relate centre of gravity to stability.",
    ],
    [
        _ask(
            "spanner",
            "Turn the nut",
            "You push with 20 N at right angles to a spanner, 0.25 m from the nut. What is the "
            "moment?",
            "Moment = force × perpendicular distance = 20 × 0.25 = 5 N m.",
            [
                ("5", "5 N m"),
                ("80", "80 N m", "Multiply the force by the distance; do not divide."),
                ("0125", "0.0125 N m", "Moment is force × distance."),
            ],
        ),
        _ask(
            "seesaw",
            "Balance the see-saw",
            "A child weighing 300 N sits 2 m to the left of the pivot. Where must a 400 N child sit "
            "to balance?",
            "Clockwise moment = anticlockwise moment: 400 × d = 300 × 2, so d = 1.5 m to the right.",
            [
                ("15", "1.5 m to the right of the pivot"),
                (
                    "2",
                    "2 m to the right",
                    "The heavier child gives a bigger moment at the same distance.",
                ),
                ("267", "2.67 m to the right", "The heavier child must sit closer, not further."),
            ],
        ),
        _ask(
            "metre-rule",
            "Balance the metre rule",
            "A uniform metre rule balances on a pivot at the 50 cm mark. A 0.5 N weight hangs at the "
            "20 cm mark. Where must a 1.0 N weight hang to balance it?",
            "0.5 × 30 = 1.0 × d, so d = 15 cm on the other side: at the 65 cm mark.",
            [
                ("65", "At the 65 cm mark"),
                ("80", "At the 80 cm mark", "That gives 1.0 × 30, twice the other moment."),
                ("35", "At the 35 cm mark", "That is on the same side as the 0.5 N weight."),
            ],
            hint="Take moments about the 50 cm mark.",
        ),
        _ask(
            "handle",
            "Fit the door handle",
            "Why is a door handle fitted far from the hinges?",
            "A larger distance gives a larger moment for the same force, so the door opens easily.",
            [
                ("moment", "A bigger moment for the same push"),
                ("look", "It looks better", "The position follows the physics of moments."),
                (
                    "force",
                    "The door is lighter there",
                    "The door's weight is the same; the distance changes.",
                ),
            ],
        ),
        _ask(
            "conditions",
            "In equilibrium",
            "A beam is in equilibrium. What must be true?",
            "The resultant force is zero and the sum of the moments about any point is zero.",
            [
                ("both", "No resultant force and no resultant moment"),
                (
                    "force",
                    "No resultant force only",
                    "A couple has no resultant force but still turns the beam.",
                ),
                ("moment", "No resultant moment only", "An unbalanced force would make it move."),
            ],
        ),
        _ask(
            "load",
            "Load the pickup",
            "You are loading a pickup with bags of cement and light mattresses. How do you load it?",
            "Heavy load low and in the middle keeps the centre of gravity low, so the vehicle is "
            "stable on bends and slopes.",
            [
                ("low", "Cement at the bottom, mattresses on top"),
                (
                    "high",
                    "Mattresses at the bottom, cement on top",
                    "A high centre of gravity makes the vehicle tip over easily on a bend.",
                ),
                (
                    "side",
                    "All the cement on one side",
                    "An off-centre load shifts the centre of gravity and can tip the vehicle.",
                ),
            ],
            safety=True,
        ),
    ],
    [
        _check(
            "vector",
            "Which is a vector quantity?",
            [("a", "Force"), ("b", "Mass"), ("c", "Energy")],
            "a",
            "A force has size and direction.",
        ),
        _check(
            "cog",
            "The centre of gravity of a uniform rod is:",
            [("a", "at its middle"), ("b", "at one end"), ("c", "outside the rod")],
            "a",
            "Its weight is spread evenly.",
        ),
        _check(
            "stable",
            "A body is most stable when it has:",
            [
                ("a", "a low centre of gravity and a wide base"),
                ("b", "a high centre of gravity"),
                ("c", "a narrow base"),
            ],
            "a",
            "It must tilt further before its weight acts outside the base.",
        ),
    ],
    safety_notes=["Keep heavy loads low and central."],
)

S4_MOMENTUM = _lesson(
    "PHY-S4-04",
    "s4-momentum-and-collisions",
    "Momentum, Impulse and Collisions",
    "Analyse a road collision with momentum and energy, and see how helmets save lives.",
    [
        "Calculate momentum and impulse.",
        "Apply conservation of momentum to collisions.",
        "Compare kinetic energy before and after elastic and inelastic collisions.",
    ],
    [
        _ask(
            "momentum",
            "Momentum of a car",
            "A 1200 kg car moves at 15 m/s. What is its momentum?",
            "p = mv = 1200 × 15 = 18 000 kg m/s.",
            [
                ("18000", "18 000 kg m/s"),
                ("80", "80 kg m/s", "Momentum is mass times velocity."),
                ("135000", "135 000 J", "That is its kinetic energy, not momentum."),
            ],
        ),
        _ask(
            "impulse",
            "Kick the ball",
            "A footballer's boot pushes the ball with 600 N for 0.05 s. What impulse does the ball "
            "get?",
            "Impulse = F × t = 600 × 0.05 = 30 N s, equal to the ball's change in momentum.",
            [
                ("30", "30 N s"),
                ("12000", "12 000 N s", "Multiply force by time; do not divide."),
                ("600", "600 N s", "Include the time of contact."),
            ],
        ),
        _ask(
            "stick",
            "A collision",
            "A 1000 kg car at 10 m/s hits a stationary 1500 kg car and they move off together. How "
            "fast?",
            "Momentum is conserved: 1000 × 10 = 2500 × v, so v = 4 m/s.",
            [
                ("4", "4 m/s"),
                ("10", "10 m/s", "The same momentum is now shared by 2500 kg."),
                ("667", "6.7 m/s", "Divide by the total mass of both cars (2500 kg)."),
            ],
            hint="Total momentum before equals total momentum after.",
        ),
        _ask(
            "energy",
            "Where did the energy go?",
            "Kinetic energy before was 50 000 J and after is 20 000 J. What happened to the rest?",
            "In an inelastic collision 30 000 J becomes heat, sound and work bending metal. Momentum "
            "is still conserved.",
            [
                ("heat", "30 000 J became heat, sound and bent metal"),
                (
                    "conserved",
                    "Kinetic energy is conserved, so I made a mistake",
                    "Kinetic energy is conserved only in elastic collisions.",
                ),
                (
                    "momentum",
                    "It became extra momentum",
                    "Momentum and energy are different quantities.",
                ),
            ],
        ),
        _ask(
            "elastic",
            "Equal balls",
            "A moving snooker ball hits an identical stationary ball head-on in an elastic "
            "collision. What happens?",
            "The moving ball stops and the other moves off at the same speed: momentum and kinetic "
            "energy are both conserved.",
            [
                ("swap", "The first stops and the second moves off at the same speed"),
                (
                    "together",
                    "They move off together at half the speed",
                    "That is a perfectly inelastic collision.",
                ),
                (
                    "bounce",
                    "The first bounces back at the same speed",
                    "Then momentum would not be conserved.",
                ),
            ],
        ),
        _ask(
            "helmet",
            "Wear the helmet",
            "Why must a moto passenger wear a properly fastened helmet?",
            "The padding makes the head stop over a longer time. The same change in momentum over a "
            "longer time means a much smaller force.",
            [
                ("time", "It makes the head stop more slowly, so the force is smaller"),
                (
                    "skip",
                    "It is only needed on long trips",
                    "Most crashes happen on short, familiar journeys.",
                ),
                (
                    "loose",
                    "It works just as well unfastened",
                    "An unfastened helmet comes off in a crash and protects nothing.",
                ),
            ],
            safety=True,
        ),
    ],
    [
        _check(
            "unit",
            "A unit of momentum is:",
            [("a", "kg m/s"), ("b", "N/m"), ("c", "J")],
            "a",
            "Also N s, the unit of impulse.",
        ),
        _check(
            "recoil",
            "A gun recoils when fired because:",
            [
                ("a", "total momentum stays zero"),
                ("b", "energy is lost"),
                ("c", "the bullet is light"),
            ],
            "a",
            "The gun gains backward momentum equal to the bullet's forward momentum.",
        ),
        _check(
            "impulse",
            "Impulse equals:",
            [("a", "change in momentum"), ("b", "change in energy"), ("c", "mass × acceleration")],
            "a",
            "FΔt = Δp.",
        ),
    ],
    safety_notes=["Always wear a fastened helmet on a moto or bicycle."],
)

S4_KIRCHHOFF = _lesson(
    "PHY-S4-05",
    "s4-kirchhoffs-laws",
    "Kirchhoff's Laws and Real Cells",
    "Use Kirchhoff's laws and a cell's internal resistance to predict currents and voltages.",
    [
        "Apply Kirchhoff's current and voltage laws.",
        "Use E = V + Ir for a cell and V = E + Ir for a cell being charged.",
        "Explain the danger of short-circuiting a battery.",
    ],
    [
        _ask(
            "junction",
            "At a junction",
            "5 A flows into a junction. One branch leaving it carries 2 A. What does the other "
            "branch carry?",
            "Kirchhoff's current law: current in = current out, so 5 = 2 + I and I = 3 A.",
            [
                ("3", "3 A"),
                ("7", "7 A", "Charge is not created at a junction: what goes in comes out."),
                ("5", "5 A", "The 5 A is shared between the two branches."),
            ],
        ),
        _ask(
            "loop",
            "Round a loop",
            "A loop has a 12 V source and three resistors. Two of them have 4 V and 5 V across them. "
            "What is across the third?",
            "Kirchhoff's voltage law: the EMFs equal the sum of the potential drops: 12 = 4 + 5 + V, "
            "so V = 3 V.",
            [
                ("3", "3 V"),
                ("21", "21 V", "The drops add up to the source voltage."),
                ("12", "12 V", "The 12 V is shared around the loop."),
            ],
        ),
        _ask(
            "current",
            "A real cell",
            "A cell of EMF 6 V and internal resistance 0.5 Ω is connected to a 2.5 Ω resistor. What "
            "current flows?",
            "I = E ÷ (R + r) = 6 ÷ 3 = 2 A.",
            [
                ("2", "2 A"),
                ("24", "2.4 A", "Include the internal resistance: 2.5 + 0.5 = 3 Ω."),
                ("12", "12 A", "Use the total resistance of the circuit."),
            ],
        ),
        _ask(
            "terminal",
            "Terminal voltage",
            "What potential difference does a voltmeter read across the cell's terminals?",
            "V = E − Ir = 6 − 2 × 0.5 = 5 V. One volt is 'lost' inside the cell.",
            [
                ("5", "5 V"),
                ("6", "6 V", "6 V is the EMF; some is lost across the internal resistance."),
                ("7", "7 V", "When a cell supplies current, V = E − Ir."),
            ],
        ),
        _ask(
            "charging",
            "Charge a battery",
            "A 12 V battery with internal resistance 0.2 Ω is being charged with 5 A. What voltage "
            "must the charger give?",
            "A battery being charged is a receptor: V = E + Ir = 12 + 5 × 0.2 = 13 V.",
            [
                ("13", "13 V"),
                ("11", "11 V", "That is a battery supplying current. Charging needs E + Ir."),
                (
                    "12",
                    "12 V",
                    "The charger must also push current through the internal resistance.",
                ),
            ],
        ),
        _ask(
            "short",
            "Put the spanner down",
            "You need to put down a metal spanner while working near a car battery. Where?",
            "A spanner across the terminals is a short circuit: a huge current that can melt metal, "
            "burn you and make the battery explode.",
            [
                ("bench", "On the bench, away from the battery"),
                (
                    "battery",
                    "On top of the battery",
                    "It can bridge the terminals: a short circuit with a huge current.",
                ),
                ("terminal", "Hanging on a terminal", "One slip and it shorts the battery."),
            ],
            safety=True,
        ),
    ],
    [
        _check(
            "kcl",
            "Kirchhoff's current law is a statement of conservation of:",
            [("a", "charge"), ("b", "energy"), ("c", "momentum")],
            "a",
            "The voltage law is conservation of energy.",
        ),
        _check(
            "emf",
            "The EMF of a cell is:",
            [
                ("a", "the energy it gives each coulomb of charge"),
                ("b", "the force on an electron"),
                ("c", "its current"),
            ],
            "a",
            "Measured in volts: joules per coulomb.",
        ),
        _check(
            "open",
            "With no current flowing, a voltmeter across a cell reads:",
            [("a", "its EMF"), ("b", "zero"), ("c", "half its EMF")],
            "a",
            "No current means no Ir drop inside.",
        ),
    ],
    safety_notes=["Never lay metal tools on or near battery terminals."],
)

S4_ENERGY_SOURCES = _lesson(
    "PHY-S4-06",
    "s4-sources-of-energy",
    "Sources of Energy in Rwanda and the World",
    "Compare renewable and non-renewable sources, size a solar panel and a small hydro plant.",
    [
        "Classify energy sources as renewable or non-renewable.",
        "Estimate the power available from the Sun and from falling water.",
        "Weigh the effects of energy use on health and the environment.",
    ],
    [
        _ask(
            "renewable",
            "Renewable or not?",
            "Which of these is a renewable energy source?",
            "River water is renewed by rain, so hydropower is renewable. Diesel, coal and peat took "
            "millions of years to form.",
            [
                ("hydro", "Hydropower from a river"),
                ("diesel", "Diesel", "Diesel comes from crude oil, which cannot be replaced."),
                ("peat", "Peat", "Peat forms far too slowly to be replaced as we use it."),
            ],
        ),
        _ask(
            "solar",
            "Size a solar panel",
            "Sunlight brings 1000 W per square metre. A 1.5 m² panel converts 20% into electricity. "
            "What is its output?",
            "Input = 1000 × 1.5 = 1500 W; useful output = 20% of 1500 = 300 W.",
            [
                ("300", "300 W"),
                ("1500", "1500 W", "Only 20% of the sunlight becomes electricity."),
                ("200", "200 W", "Multiply by the area of 1.5 m² first."),
            ],
        ),
        _ask(
            "hydro",
            "A small hydro plant",
            "2 m³ of water falls 20 m every second. What power does the falling water give, at "
            "most?",
            "Each second 2000 kg falls 20 m: P = mgh ÷ t = 2000 × 9.8 × 20 = 392 000 W ≈ 390 kW.",
            [
                ("392", "About 390 kW"),
                ("40", "40 W", "Change the volume to mass (2000 kg) and include g."),
                ("40000", "40 kW", "You left out g."),
            ],
            hint="1 m³ of water has a mass of 1000 kg.",
        ),
        _ask(
            "biogas",
            "Cook with biogas",
            "A family cooks with biogas from cow dung. What energy change happens at the stove?",
            "Chemical energy in the gas becomes heat (and some light) when it burns.",
            [
                ("chemical-heat", "Chemical energy to heat"),
                (
                    "heat-chemical",
                    "Heat to chemical energy",
                    "Burning releases stored chemical energy.",
                ),
                (
                    "electric",
                    "Electrical energy to heat",
                    "No electricity is involved in burning gas.",
                ),
            ],
        ),
        _ask(
            "charcoal",
            "Charcoal indoors",
            "It is raining and someone wants to bring a lit charcoal stove into a closed room. What "
            "do you say?",
            "Burning charcoal makes carbon monoxide, which has no smell and can kill. Keep the stove "
            "outside or where air flows freely.",
            [
                ("outside", "Keep it outside or in a well-ventilated place"),
                (
                    "closed",
                    "Bring it in and close the door to keep warm",
                    "Carbon monoxide builds up in a closed room. It has no smell and can kill.",
                ),
                (
                    "sleep",
                    "Leave it burning in the bedroom overnight",
                    "This is how carbon monoxide poisoning happens in sleep.",
                ),
            ],
            safety=True,
        ),
        _ask(
            "geothermal",
            "Heat from below",
            "Rwanda's volcanic north-west is explored for geothermal energy. Where does that energy "
            "come from?",
            "Heat inside the Earth, from its hot interior, warms rocks and water underground.",
            [
                ("earth", "Heat from inside the Earth"),
                (
                    "sun",
                    "Sunlight on the volcanoes",
                    "Geothermal heat comes from below, not from the Sun.",
                ),
                ("wind", "Wind on the mountains", "That would be wind energy."),
            ],
        ),
    ],
    [
        _check(
            "secondary",
            "Electricity is called a secondary energy source because:",
            [
                ("a", "it is made from a primary source"),
                ("b", "it is renewable"),
                ("c", "it is weak"),
            ],
            "a",
            "It is generated from hydro, solar, methane, diesel and so on.",
        ),
        _check(
            "sun",
            "The original source of the energy in wood, wind and rivers is:",
            [("a", "the Sun"), ("b", "the Moon"), ("c", "the Earth's core")],
            "a",
            "Plants grow by sunlight, and the Sun drives wind and rain.",
        ),
        _check(
            "nonrenewable",
            "A non-renewable source is one that:",
            [
                ("a", "cannot be replaced as fast as we use it"),
                ("b", "gives no pollution"),
                ("c", "is free"),
            ],
            "a",
            "Fossil fuels took millions of years to form.",
        ),
    ],
    safety_notes=["Never burn charcoal in a closed room: carbon monoxide has no smell."],
)

S4_POWER_GENERATION = _lesson(
    "PHY-S4-07",
    "s4-energy-degradation-and-power-generation",
    "Energy Degradation and Power Generation",
    "Follow energy through a power station and see why electricity travels at high voltage.",
    [
        "Explain energy degradation and efficiency.",
        "Describe how a generator and a power station work.",
        "Explain why power is transmitted at high voltage.",
    ],
    [
        _ask(
            "degradation",
            "Where does it go?",
            "A moto brakes to a stop. Its kinetic energy is 'lost'. What really happened?",
            "It became heat in the brakes and surroundings: still there, but spread out and much "
            "less useful. That is energy degradation.",
            [
                ("spread", "It became spread-out heat that is hard to use"),
                ("destroyed", "It was destroyed", "Energy is never destroyed."),
                (
                    "stored",
                    "It was stored in the brakes for later",
                    "The heat spreads into the air and cannot easily be used again.",
                ),
            ],
        ),
        _ask(
            "efficiency",
            "Compare lamps",
            "An LED lamp uses 10 W and gives out 4 W as light. What is its efficiency?",
            "Efficiency = 4 ÷ 10 × 100% = 40%. The other 6 W becomes heat.",
            [
                ("40", "40%"),
                ("250", "250%", "Divide the useful output by the input."),
                ("60", "60%", "60% is the energy wasted as heat."),
            ],
        ),
        _ask(
            "generator",
            "Inside a generator",
            "How does a generator produce electricity?",
            "A coil turns in a magnetic field (or a magnet turns in a coil), inducing a voltage: "
            "electromagnetic induction.",
            [
                ("induction", "A coil and a magnet move relative to each other"),
                ("chemical", "A chemical reaction in cells", "That is a battery."),
                (
                    "friction",
                    "Rubbing produces charge",
                    "That is static electricity, not a generator.",
                ),
            ],
        ),
        _ask(
            "station",
            "A thermal power station",
            "In a diesel or methane power station, what is the order of energy changes?",
            "Chemical (fuel) → heat → kinetic (turbine or engine) → electrical (generator).",
            [
                ("order", "Chemical → heat → kinetic → electrical"),
                (
                    "reverse",
                    "Electrical → kinetic → heat → chemical",
                    "That is the reverse of what a power station does.",
                ),
                (
                    "direct",
                    "Chemical → electrical directly",
                    "The fuel first heats something that drives the generator.",
                ),
            ],
        ),
        _ask(
            "transmission",
            "Send it far",
            "100 kW is sent along lines with 2 Ω resistance. At 1000 V the current is 100 A and "
            "20 kW is lost as heat. How much is lost if it is sent at 10 000 V?",
            "At 10 000 V the current is 10 A, and loss = I²R = 10² × 2 = 200 W: a hundred times "
            "less.",
            [
                ("200", "200 W"),
                (
                    "2000",
                    "2 kW",
                    "The loss depends on I²: one tenth the current gives one hundredth the loss.",
                ),
                (
                    "20000",
                    "20 kW, the same",
                    "A higher voltage means a smaller current and much less heat.",
                ),
            ],
            hint="Find the new current first, then use P = I²R.",
        ),
        _ask(
            "transformer",
            "Step down for homes",
            "Which device lowers the high transmission voltage before it reaches homes?",
            "A step-down transformer, which has fewer turns on its secondary coil.",
            [
                ("step-down", "A step-down transformer"),
                (
                    "step-up",
                    "A step-up transformer",
                    "That raises the voltage at the power station.",
                ),
                ("resistor", "A large resistor", "A resistor would waste the power as heat."),
            ],
        ),
    ],
    [
        _check(
            "conservation",
            "In any energy change, the total energy:",
            [("a", "stays the same"), ("b", "increases"), ("c", "decreases")],
            "a",
            "It is conserved, but becomes less useful.",
        ),
        _check(
            "sankey",
            "A Sankey diagram shows:",
            [
                ("a", "how input energy splits into useful and wasted parts"),
                ("b", "a circuit"),
                ("c", "a lens"),
            ],
            "a",
            "The width of each arrow is the amount of energy.",
        ),
        _check(
            "ac",
            "Mains supply uses a.c. mainly because:",
            [
                ("a", "transformers need a.c."),
                ("b", "a.c. is safer"),
                ("c", "d.c. cannot light lamps"),
            ],
            "a",
            "Transformers work only with changing currents.",
        ),
    ],
)

S4_PROJECTILES = _lesson(
    "PHY-S4-08",
    "s4-projectile-and-circular-motion",
    "Projectiles and Circular Motion",
    "Throw a ball from a table, kick one at an angle and take a bend safely.",
    [
        "Treat horizontal and vertical motion of a projectile separately.",
        "Calculate time of flight, range and maximum height.",
        "Calculate centripetal acceleration and force.",
    ],
    [
        _ask(
            "time",
            "Roll it off the table",
            "A ball leaves the edge of a 4.9 m high wall horizontally at 3 m/s. How long does it "
            "take to land?",
            "Vertically it falls from rest: t = √(2h ÷ g) = √(2 × 4.9 ÷ 9.8) = 1 s. The horizontal "
            "speed does not change this.",
            [
                ("1", "1 s"),
                ("16", "1.6 s", "The horizontal speed does not affect the fall time."),
                ("05", "0.5 s", "Use h = ½gt² for the vertical motion."),
            ],
        ),
        _ask(
            "range",
            "How far out?",
            "How far from the wall does it land?",
            "Horizontal distance = horizontal speed × time = 3 × 1 = 3 m.",
            [
                ("3", "3 m"),
                ("49", "4.9 m", "4.9 m is the height of the wall."),
                ("98", "9.8 m", "Use the horizontal speed, 3 m/s."),
            ],
        ),
        _ask(
            "horizontal",
            "During the flight",
            "Ignoring air resistance, what happens to the ball's horizontal velocity while it falls?",
            "No horizontal force acts, so the horizontal velocity stays 3 m/s all the way.",
            [
                ("constant", "It stays the same"),
                ("increase", "It increases", "Gravity acts vertically only."),
                (
                    "decrease",
                    "It decreases to zero",
                    "Without air resistance nothing slows it horizontally.",
                ),
            ],
        ),
        _ask(
            "height",
            "Kick at an angle",
            "A ball is kicked at 20 m/s at 30° to the ground. What is its greatest height?",
            "Vertical speed = 20 sin 30° = 10 m/s. h = u² ÷ 2g = 100 ÷ 19.6 ≈ 5.1 m.",
            [
                ("51", "About 5.1 m"),
                ("204", "About 20.4 m", "Use only the vertical part of the speed: 10 m/s."),
                ("10", "About 10 m", "h = (10 m/s)² ÷ (2 × 9.8)."),
            ],
            hint="Use the vertical component, u sin θ.",
        ),
        _ask(
            "bend",
            "Round the bend",
            "A 1000 kg car goes round a bend of radius 50 m at 10 m/s. What centripetal force does "
            "the road need to give?",
            "a = v² ÷ r = 100 ÷ 50 = 2 m/s², so F = ma = 1000 × 2 = 2000 N, supplied by friction "
            "on the tyres.",
            [
                ("2000", "2000 N"),
                ("200", "200 N", "a = v² ÷ r: square the speed."),
                ("20", "20 N", "Multiply the acceleration by the car's mass."),
            ],
        ),
        _ask(
            "wet-bend",
            "A wet bend",
            "The same bend is wet and slippery. What should the driver do?",
            "The force needed grows with v². On a wet road friction may not be enough, and the car "
            "slides off along a tangent. Slow down before the bend.",
            [
                ("slow", "Slow down before the bend"),
                (
                    "same",
                    "Take it at the same speed",
                    "Less friction may not provide the centripetal force: the car slides outwards.",
                ),
                (
                    "brake",
                    "Brake hard in the middle of the bend",
                    "Braking hard mid-bend uses up the grip the tyres need to turn.",
                ),
            ],
            safety=True,
        ),
    ],
    [
        _check(
            "angle",
            "Without air resistance, which launch angle gives the longest range?",
            [("a", "45°"), ("b", "30°"), ("c", "90°")],
            "a",
            "Range = u² sin 2θ ÷ g, greatest when 2θ = 90°.",
        ),
        _check(
            "towards",
            "The centripetal force on a body moving in a circle points:",
            [("a", "towards the centre"), ("b", "outwards"), ("c", "along the motion")],
            "a",
            "It changes the direction of the velocity, not the speed.",
        ),
        _check(
            "top",
            "At the highest point of a projectile's path, its vertical velocity is:",
            [("a", "zero"), ("b", "greatest"), ("c", "equal to the launch speed")],
            "a",
            "Only the horizontal velocity remains.",
        ),
    ],
    safety_notes=["Slow down before a bend, never in the middle of it."],
)

S4_GRAVITATION = _lesson(
    "PHY-S4-09",
    "s4-gravitational-field",
    "Universal Gravitation and Planetary Motion",
    "Use Newton's law of gravitation and Kepler's laws to reason about the Earth, Moon and planets.",
    [
        "Apply Newton's law of universal gravitation.",
        "Relate g to G and explain weight on other worlds.",
        "Apply Kepler's laws and the idea of escape velocity.",
    ],
    [
        _ask(
            "distance",
            "Move them apart",
            "The distance between two masses is doubled. What happens to the gravitational force?",
            "F = Gm₁m₂ ÷ r²: doubling r divides the force by 4.",
            [
                ("quarter", "It becomes a quarter"),
                ("half", "It halves", "The force depends on 1/r², not 1/r."),
                ("double", "It doubles", "Gravity gets weaker with distance."),
            ],
        ),
        _ask(
            "orbit-g",
            "Up in orbit",
            "g at the Earth's surface is 9.8 m/s². What is it at a distance of two Earth radii from "
            "the Earth's centre?",
            "g = GM ÷ r²: twice the distance gives a quarter: 9.8 ÷ 4 ≈ 2.45 m/s².",
            [
                ("245", "About 2.45 m/s²"),
                ("49", "4.9 m/s²", "g falls as 1/r², so divide by 4, not 2."),
                ("0", "Zero", "Gravity is weaker in orbit but not zero."),
            ],
        ),
        _ask(
            "moon",
            "Weigh yourself on the Moon",
            "A 60 kg learner goes to the Moon, where g is about 1.6 m/s². What are their mass and "
            "weight there?",
            "Mass does not change: 60 kg. Weight = mg = 60 × 1.6 = 96 N.",
            [
                ("both", "Mass 60 kg, weight about 96 N"),
                (
                    "mass-changes",
                    "Mass 10 kg, weight 96 N",
                    "Mass is the amount of matter; it is the same everywhere.",
                ),
                ("same", "Mass 60 kg, weight 588 N", "588 N is the weight on Earth."),
            ],
        ),
        _ask(
            "kepler",
            "A planet's year",
            "A planet orbits the Sun at 4 times the Earth's distance. How long is its year?",
            "Kepler's third law: T² ∝ r³. T² = 4³ = 64, so T = 8 Earth years.",
            [
                ("8", "8 Earth years"),
                ("4", "4 Earth years", "The period grows faster than the distance: T² ∝ r³."),
                ("64", "64 Earth years", "64 is T². Take the square root."),
            ],
            hint="T² is proportional to r³.",
        ),
        _ask(
            "escape",
            "Leave the Earth",
            "About how fast must an object be launched from the Earth's surface to escape its "
            "gravity completely (ignoring air)?",
            "Escape velocity √(2GM ÷ R) is about 11.2 km/s for the Earth.",
            [
                ("11", "About 11 km/s"),
                ("98", "9.8 m/s", "That is the value of g, an acceleration, not a speed."),
                ("300000", "300 000 km/s", "That is the speed of light."),
            ],
        ),
        _ask(
            "potential",
            "Gravitational potential",
            "Where is gravitational potential taken as zero?",
            "At infinity. Everywhere closer is negative, because work must be done to pull a mass "
            "away.",
            [
                ("infinity", "Infinitely far away"),
                (
                    "surface",
                    "At the Earth's surface",
                    "It is convenient for small heights, but not for the full field.",
                ),
                (
                    "centre",
                    "At the Earth's centre",
                    "Potential is lowest (most negative) near the mass.",
                ),
            ],
        ),
    ],
    [
        _check(
            "G",
            "The universal gravitational constant G is about:",
            [("a", "6.67 × 10⁻¹¹ N m² kg⁻²"), ("b", "9.8 m/s²"), ("c", "3 × 10⁸ m/s")],
            "a",
            "It is the same everywhere in the universe.",
        ),
        _check(
            "geostationary",
            "A geostationary satellite has a period of:",
            [("a", "24 hours"), ("b", "1 hour"), ("c", "1 year")],
            "a",
            "It turns with the Earth, staying above one place.",
        ),
        _check(
            "first",
            "Kepler's first law says planets move in:",
            [
                ("a", "ellipses with the Sun at one focus"),
                ("b", "perfect circles round the Earth"),
                ("c", "straight lines"),
            ],
            "a",
            "Most orbits are nearly circular ellipses.",
        ),
    ],
)

S4_ELECTRIC_FIELDS = _lesson(
    "PHY-S4-10",
    "s4-electric-and-potential-fields",
    "Electric Fields, Potential and Lightning Arrestors",
    "Use Coulomb's law, field strength and potential difference, then explain a lightning arrestor.",
    [
        "Apply Coulomb's law.",
        "Calculate electric field strength and work done moving a charge.",
        "Explain charge density at points and how a lightning arrestor protects a building.",
    ],
    [
        _ask(
            "coulomb",
            "Two charges",
            "Charges of 2 μC and 3 μC are 0.3 m apart in air. What force acts between them? "
            "(k = 9 × 10⁹ N m² C⁻²)",
            "F = kq₁q₂ ÷ r² = 9 × 10⁹ × 6 × 10⁻¹² ÷ 0.09 = 0.6 N.",
            [
                ("06", "0.6 N"),
                ("018", "0.18 N", "Square the distance: r² = 0.09 m²."),
                ("6", "6 N", "Check the powers of ten: 2 μC × 3 μC = 6 × 10⁻¹² C²."),
            ],
        ),
        _ask(
            "triple",
            "Move them apart",
            "The distance between the two charges is tripled. The force becomes:",
            "F ∝ 1/r², so tripling r divides the force by 9.",
            [
                ("ninth", "One ninth"),
                ("third", "One third", "The force depends on 1/r²."),
                ("triple", "Three times bigger", "Electric force weakens with distance."),
            ],
        ),
        _ask(
            "field",
            "Field strength",
            "A 4 μC charge feels a force of 0.02 N at a point. What is the field strength there?",
            "E = F ÷ q = 0.02 ÷ (4 × 10⁻⁶) = 5000 N/C.",
            [
                ("5000", "5000 N/C"),
                ("8e8", "8 × 10⁻⁸ N/C", "Field strength is force divided by charge."),
                ("0005", "0.005 N/C", "Use the charge in coulombs: 4 × 10⁻⁶ C."),
            ],
        ),
        _ask(
            "plates",
            "Between the plates",
            "Two parallel plates 4 cm apart have 200 V between them. What is the field between "
            "them?",
            "E = V ÷ d = 200 ÷ 0.04 = 5000 V/m, the same everywhere between the plates.",
            [
                ("5000", "5000 V/m"),
                ("50", "50 V/m", "Use the distance in metres: 0.04 m."),
                ("8", "8 V/m", "E = V ÷ d, not V × d."),
            ],
        ),
        _ask(
            "work",
            "Move an electron",
            "An electron (charge 1.6 × 10⁻¹⁹ C) is accelerated through 100 V. How much energy does "
            "it gain?",
            "W = qV = 1.6 × 10⁻¹⁹ × 100 = 1.6 × 10⁻¹⁷ J (100 electronvolts).",
            [
                ("16e17", "1.6 × 10⁻¹⁷ J"),
                ("16e21", "1.6 × 10⁻²¹ J", "Multiply by 100, do not divide."),
                ("100j", "100 J", "That would be for one coulomb, not one electron."),
            ],
        ),
        _ask(
            "arrestor",
            "Protect the school",
            "A lightning arrestor on the school roof has a pointed tip and a thick copper strip to a "
            "metal plate in the ground. The strip has come loose from the plate. What do you do?",
            "The arrestor protects only if charge has a low-resistance path to earth. Report it so "
            "it is repaired before the rainy season; never touch it during a storm.",
            [
                ("report", "Report it for repair before the next storm"),
                (
                    "ignore",
                    "Ignore it: the pointed tip still protects",
                    "Without a path to earth the current can jump into the building.",
                ),
                (
                    "storm-fix",
                    "Fix it yourself during the next storm",
                    "Never touch an arrestor or its strip in a storm: it may carry the strike.",
                ),
            ],
            safety=True,
        ),
    ],
    [
        _check(
            "points",
            "A lightning arrestor has a sharp point because:",
            [
                ("a", "charge density and field are greatest at points"),
                ("b", "points are cheaper"),
                ("c", "points attract rain"),
            ],
            "a",
            "The strong field ionises air and helps discharge the cloud gently.",
        ),
        _check(
            "direction",
            "The direction of an electric field is the way the force acts on:",
            [("a", "a positive charge"), ("b", "an electron"), ("c", "a neutron")],
            "a",
            "An electron feels a force opposite to the field.",
        ),
        _check(
            "volt",
            "One volt is:",
            [
                ("a", "one joule per coulomb"),
                ("b", "one coulomb per second"),
                ("c", "one newton per coulomb"),
            ],
            "a",
            "Potential difference is work done per unit charge.",
        ),
    ],
    safety_notes=["Stay away from lightning arrestors, metal roofs and pipes during a storm."],
)

S4_THERMODYNAMICS = _lesson(
    "PHY-S4-11",
    "s4-thermodynamics",
    "Thermodynamics: Engines and Refrigerators",
    "Apply the first and second laws to a gas, a moto engine and a fridge.",
    [
        "Apply the first law of thermodynamics.",
        "Describe the four-stroke petrol and diesel engines.",
        "Explain efficiency limits and how a refrigerator moves heat.",
    ],
    [
        _ask(
            "first-law",
            "Heat a gas",
            "A gas receives 500 J of heat and does 200 J of work pushing a piston. What is the "
            "change in its internal energy?",
            "First law: ΔU = Q − W = 500 − 200 = 300 J.",
            [
                ("300", "+300 J"),
                ("700", "+700 J", "Work done by the gas uses up some of the heat: subtract it."),
                ("m300", "−300 J", "The gas gains more heat than the work it does."),
            ],
        ),
        _ask(
            "pump",
            "A warm pump",
            "Pumping up a bicycle tyre quickly makes the pump warm. Why?",
            "Work is done on the air faster than heat can escape, so its internal energy, and "
            "temperature, rise.",
            [
                ("work", "Work done on the air raises its internal energy"),
                (
                    "outside",
                    "The air outside is hot",
                    "The warming comes from compressing the air.",
                ),
                ("cold", "Compression always cools a gas", "Compressing a gas quickly warms it."),
            ],
        ),
        _ask(
            "strokes",
            "Four strokes",
            "What is the order of the strokes in a four-stroke petrol engine?",
            "Intake, compression, power, exhaust.",
            [
                ("order", "Intake, compression, power, exhaust"),
                (
                    "power-first",
                    "Power, intake, exhaust, compression",
                    "The fuel-air mixture must be drawn in and compressed first.",
                ),
                (
                    "exhaust",
                    "Intake, exhaust, compression, power",
                    "The burnt gases leave after the power stroke.",
                ),
            ],
        ),
        _ask(
            "diesel",
            "Diesel ignition",
            "How is the fuel lit in a diesel engine?",
            "Air is compressed so strongly that it becomes hot enough to ignite the fuel sprayed "
            "in. There is no spark plug.",
            [
                ("compression", "By the heat of strongly compressed air"),
                ("spark", "By a spark plug", "That is a petrol engine."),
                ("flame", "By a pilot flame", "Engines do not use a flame."),
            ],
        ),
        _ask(
            "efficiency",
            "How efficient?",
            "An engine takes in 1000 J of heat and does 300 J of work. What is its efficiency, and "
            "where does the rest go?",
            "300 ÷ 1000 = 30%. The other 700 J must be given out as heat: the second law says no "
            "heat engine can turn all its heat into work.",
            [
                ("30", "30%, and 700 J is given out as heat"),
                (
                    "100",
                    "100% if it is well built",
                    "The second law forbids a perfect heat engine.",
                ),
                ("70", "70%", "70% is the heat given out, not the useful work."),
            ],
        ),
        _ask(
            "radiator",
            "An overheating engine",
            "A vehicle's engine is overheating and you want to check the coolant. What do you do?",
            "The coolant is under pressure, so it is above its normal boiling point. Opening the cap "
            "hot lets it boil out and scald. Wait until the engine is cool.",
            [
                ("wait", "Wait until it cools, then open the cap slowly with a cloth"),
                (
                    "now",
                    "Open the radiator cap at once",
                    "Pressurised hot coolant can boil out violently and scald you.",
                ),
                (
                    "water",
                    "Pour cold water on the hot engine",
                    "Sudden cooling can crack hot metal, and the steam can scald.",
                ),
            ],
            safety=True,
        ),
    ],
    [
        _check(
            "second",
            "Heat flows by itself:",
            [("a", "from hot to cold"), ("b", "from cold to hot"), ("c", "in either direction")],
            "a",
            "A fridge needs work to move heat the other way.",
        ),
        _check(
            "fridge",
            "A refrigerator moves heat:",
            [
                ("a", "from inside to the room, using work"),
                ("b", "from the room to inside"),
                ("c", "nowhere: it makes cold"),
            ],
            "a",
            "The coils at the back are warm because they give the heat out.",
        ),
        _check(
            "internal",
            "Internal energy of a gas is the:",
            [
                ("a", "total kinetic and potential energy of its molecules"),
                ("b", "heat it contains"),
                ("c", "work it can do"),
            ],
            "a",
            "For an ideal gas it depends on temperature only.",
        ),
    ],
    safety_notes=["Never open a hot radiator cap."],
)

S4_SOLAR_SYSTEM = _lesson(
    "PHY-S4-12",
    "s4-solar-system",
    "The Solar System: Scale, Eclipses and Planets",
    "Explore the scale of the solar system, the Moon's phases, eclipses and the planets.",
    [
        "Describe the scale and structure of the solar system.",
        "Explain the phases of the Moon and eclipses.",
        "Describe planets, comets, meteors and asteroids, and view the Sun safely.",
    ],
    [
        _ask(
            "light-time",
            "Sunlight's journey",
            "The Sun is about 150 million km away and light travels 300 000 km/s. How long does "
            "sunlight take to reach us?",
            "t = 150 000 000 ÷ 300 000 = 500 s, about 8 minutes.",
            [
                ("8min", "About 8 minutes"),
                ("instant", "No time at all", "Light is fast but not instant."),
                ("8h", "About 8 hours", "500 s is a little over 8 minutes."),
            ],
        ),
        _ask(
            "phases",
            "Phases of the Moon",
            "Why does the Moon show phases?",
            "Half the Moon is always lit by the Sun. As it orbits the Earth we see different amounts "
            "of that lit half.",
            [
                ("view", "We see different parts of its sunlit half as it orbits"),
                (
                    "shadow",
                    "The Earth's shadow covers part of it",
                    "That is a lunar eclipse, which is rare.",
                ),
                (
                    "clouds",
                    "Clouds hide part of it",
                    "Phases follow the same monthly cycle whatever the weather.",
                ),
            ],
        ),
        _ask(
            "lunar-eclipse",
            "A lunar eclipse",
            "During a lunar eclipse, what is the order of Sun, Earth and Moon?",
            "The Earth is between the Sun and the Moon, so its shadow falls on the Moon. It can only "
            "happen at full moon.",
            [
                ("earth-middle", "Sun – Earth – Moon"),
                ("moon-middle", "Sun – Moon – Earth", "That is a solar eclipse."),
                (
                    "sun-middle",
                    "Earth – Sun – Moon",
                    "Then the Sun would block our view of the Moon.",
                ),
            ],
        ),
        _ask(
            "solar-eclipse",
            "Watch a solar eclipse",
            "A partial solar eclipse is visible from your school. How do you watch it?",
            "Use certified eclipse glasses or project the Sun through a pinhole onto card. Ordinary "
            "sunglasses, phone screens and binoculars do not protect your eyes.",
            [
                ("pinhole", "With eclipse glasses or a pinhole projector"),
                (
                    "sunglasses",
                    "Through dark sunglasses",
                    "Sunglasses let through enough light to burn the retina.",
                ),
                (
                    "binoculars",
                    "Through binoculars for a closer look",
                    "Binoculars focus sunlight into the eye and can blind instantly.",
                ),
            ],
            safety=True,
        ),
        _ask(
            "planets",
            "Order the planets",
            "Which list is in order outwards from the Sun?",
            "Mercury, Venus, Earth, Mars, then the giants Jupiter, Saturn, Uranus and Neptune.",
            [
                ("order", "Mercury, Venus, Earth, Mars"),
                (
                    "venus-first",
                    "Venus, Mercury, Earth, Mars",
                    "Mercury is the closest planet to the Sun.",
                ),
                (
                    "mars",
                    "Mercury, Venus, Mars, Earth",
                    "Earth is the third planet; Mars the fourth.",
                ),
            ],
        ),
        _ask(
            "comet",
            "A comet's tail",
            "Which way does a comet's tail point?",
            "Away from the Sun: sunlight and the solar wind push the gas and dust outwards.",
            [
                ("away", "Away from the Sun"),
                (
                    "behind",
                    "Always behind the comet's motion",
                    "The tail points away from the Sun, even when the comet moves away.",
                ),
                ("towards", "Towards the Sun", "Radiation and the solar wind push it away."),
            ],
        ),
    ],
    [
        _check(
            "meteorite",
            "A meteorite is:",
            [
                ("a", "a rock from space that reaches the ground"),
                ("b", "a streak of light in the sky"),
                ("c", "a small planet"),
            ],
            "a",
            "The streak of light is a meteor.",
        ),
        _check(
            "asteroids",
            "The main asteroid belt lies between:",
            [("a", "Mars and Jupiter"), ("b", "Earth and Mars"), ("c", "Saturn and Uranus")],
            "a",
            "Most asteroids orbit there.",
        ),
        _check(
            "kepler2",
            "A planet moves fastest in its orbit when it is:",
            [
                ("a", "closest to the Sun"),
                ("b", "furthest from the Sun"),
                ("c", "it never changes speed"),
            ],
            "a",
            "Kepler's second law: equal areas in equal times.",
        ),
    ],
    safety_notes=["Never look directly at the Sun, even during an eclipse."],
)


# =============================================================================================
# The course
# =============================================================================================

S2_UNITS = [
    (
        "Sources of errors in measurement",
        "Identify and explain sources of error in measurement.",
        S2_MEASUREMENT,
    ),
    (
        "Quantitative analysis of linear motion",
        "Interpret and solve problems on linear motion.",
        S2_MOTION,
    ),
    (
        "Frictional force",
        "Explain the effects of friction and its importance in life.",
        S2_FRICTION,
    ),
    (
        "Density and pressure in solids and fluids",
        "Define pressure and explain the factors affecting it.",
        S2_PRESSURE,
    ),
    (
        "Measuring liquid pressure with a manometer",
        "Explain how a manometer measures pressure.",
        S2_MANOMETER,
    ),
    (
        "Application of Pascal's principle",
        "Explain transmission of pressure in fluids and its uses.",
        S2_PASCAL,
    ),
    (
        "Archimedes' principle and atmospheric pressure",
        "Apply Archimedes' principle and measure atmospheric pressure.",
        S2_ARCHIMEDES,
    ),
    ("Work, power and energy", "Relate work, power and energy.", S2_WORK),
    (
        "Conservation of mechanical energy",
        "Apply conservation of mechanical energy to an isolated system.",
        S2_CONSERVATION,
    ),
    ("Gas laws' experiments", "Describe and analyse gas-law experiments.", S2_GAS_LAWS),
    (
        "Magnetization and demagnetization",
        "Describe methods of magnetising and demagnetising.",
        S2_MAGNETISM,
    ),
    (
        "Applications of electrostatics",
        "Explain applications of static charges.",
        S2_ELECTROSTATICS,
    ),
    (
        "Arrangement of resistors",
        "Describe arrangements of resistors in a simple circuit.",
        S2_RESISTORS,
    ),
    (
        "Reflection of light in curved mirrors",
        "Analyse the applications of reflected light.",
        S2_MIRRORS,
    ),
    ("Basic electronic components", "Explain how basic electronic devices work.", S2_ELECTRONICS),
]

S4_UNITS = [
    ("Thin lenses", "Explain the properties of lenses and image formation.", S4_LENSES),
    (
        "Simple and compound optical instruments",
        "Analyse optical instruments and their magnifying power.",
        S4_INSTRUMENTS,
    ),
    (
        "Moments and equilibrium",
        "Explain the principle of moments and apply it to equilibrium.",
        S4_MOMENTS,
    ),
    (
        "Work, energy and power: momentum and collisions",
        "Evaluate work, energy, power and collisions.",
        S4_MOMENTUM,
    ),
    (
        "Kirchhoff's laws and electric circuits",
        "Analyse electric circuits using Kirchhoff's laws.",
        S4_KIRCHHOFF,
    ),
    ("Sources of energy in the world", "Evaluate energy sources in the world.", S4_ENERGY_SOURCES),
    (
        "Energy degradation and power generation",
        "Analyse energy degradation and power generation.",
        S4_POWER_GENERATION,
    ),
    (
        "Projectile and uniform circular motion",
        "Solve problems on projectile and circular motion.",
        S4_PROJECTILES,
    ),
    (
        "Universal gravitational field",
        "Explain gravitational fields and their role in planetary motion.",
        S4_GRAVITATION,
    ),
    (
        "Effects of electric and potential fields",
        "Analyse electric and potential fields.",
        S4_ELECTRIC_FIELDS,
    ),
    (
        "Application of thermodynamics laws",
        "Evaluate applications of the first and second laws of thermodynamics.",
        S4_THERMODYNAMICS,
    ),
    (
        "General structure of the solar system",
        "Describe the general structure of the solar system.",
        S4_SOLAR_SYSTEM,
    ),
]


def _units(level, units):
    """Modules and competencies for one year, in the books' unit order."""

    modules, competencies = [], {}
    for number, (title, competence, lesson) in enumerate(units, start=1):
        code = f"PHY-{level}-{number:02d}"
        if lesson["competencies"] != [code]:
            raise ValueError(
                f"{lesson['slug']} is filed under {lesson['competencies']}, not {code}."
            )
        competencies[code] = {
            "title": title,
            "description": competence,
            "curriculum_reference": f"REB Physics {level} (2020), Unit {number}",
            "mastery_threshold": 80,
        }
        modules.append(
            {
                "code": f"{level.lower()}-unit-{number:02d}",
                "title": f"{level} · Unit {number}: {title}",
                "description": competence,
                "lessons": [lesson],
            }
        )
    return modules, competencies


_S2_MODULES, _S2_COMPETENCIES = _units("S2", S2_UNITS)
_S4_MODULES, _S4_COMPETENCIES = _units("S4", S4_UNITS)

PHYSICS_COURSE = {
    "slug": "physics-senior-2-and-4",
    "title": "Physics: Senior 2 and Senior 4",
    "trade": "Physics",
    "description": (
        "Interactive practice for every unit of Senior 2 and Senior 4 physics: measure, calculate, "
        "decide and get an explanation for every choice. " + CREDIT
    ),
    "program": {"code": "secondary-physics", "name": "Secondary Physics"},
    "modules": _S2_MODULES + _S4_MODULES,
    "competencies": {**_S2_COMPETENCIES, **_S4_COMPETENCIES},
}

PHYSICS_COURSE_DETAILS = {
    "summary": (
        "Practise every unit of Senior 2 and Senior 4 physics: 27 short investigations with an "
        "explanation for every answer."
    ),
    "access": "public",
    "level": "intermediate",
    "age_group": "Secondary school (S2 and S4)",
    "duration_hours": 12,
    "language": "English",
    "delivery": "virtual",
    "outcomes": [
        "Solve problems on motion, forces, pressure, energy and electricity.",
        "Predict images formed by mirrors, lenses and optical instruments.",
        "Explain fields, thermodynamics and the solar system with everyday examples.",
        "Choose safe actions around electricity, pressure, storms, heat and the Sun.",
    ],
    "requirements": [
        "A phone, tablet or computer with a recent web browser.",
        "A calculator helps for the S4 units.",
        "Sign in with a free account to save your progress.",
    ],
    "prerequisites": [
        "Senior 1 science for the S2 units; the S2 units for the S4 units.",
    ],
    "recognition": (
        "Practice aligned to the REB competence-based Physics curriculum for S2 and S4. OPedu "
        "issues no certificates; teachers may use the results as class evidence."
    ),
}
