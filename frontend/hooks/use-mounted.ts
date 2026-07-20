import { useSyncExternalStore } from "react";

const emptySubscribe = () => () => {};

/** True only after client hydration — avoids the setState-in-effect
 * anti-pattern the "mounted" flag idiom usually relies on. Use this to defer
 * rendering anything that depends on browser-only state (e.g. resolved
 * theme) until after hydration. */
export function useMounted(): boolean {
  return useSyncExternalStore(
    emptySubscribe,
    () => true,
    () => false,
  );
}
