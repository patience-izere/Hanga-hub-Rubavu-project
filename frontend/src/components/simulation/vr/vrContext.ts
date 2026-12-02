import { createContext, useContext } from "react";

/** Whether the scene is being shown in a headset, for parts that draw differently there. */
export const VrPresentingContext = createContext(false);

export function useVrPresenting() {
  return useContext(VrPresentingContext);
}
