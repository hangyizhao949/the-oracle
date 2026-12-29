import { useEffect, useRef } from "react";

type OrbitMotionOptions = { quiet?: boolean; paused?: boolean };

export function useOrbitMotion({ quiet = false, paused = false }: OrbitMotionOptions = {}) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const element = ref.current;
    if (!element) return undefined;

    let frame = 0;
    let resizeTimer = 0;
    let targetX = 0;
    let targetY = 0;
    let currentX = 0;
    let currentY = 0;

    const stop = () => {
      if (frame) cancelAnimationFrame(frame);
      frame = 0;
    };

    const start = () => {
      if (!frame && document.visibilityState !== "hidden") frame = requestAnimationFrame(render);
    };

    const render = () => {
      frame = 0;
      const response = paused ? 0 : quiet ? 0.18 : 1;
      currentX += (targetX * response - currentX) * 0.08;
      currentY += (targetY * response - currentY) * 0.08;
      element.style.setProperty("--orbit-pointer-x", currentX.toFixed(3));
      element.style.setProperty("--orbit-pointer-y", currentY.toFixed(3));
      const settled = paused || (Math.abs(targetX - currentX) < 0.002 && Math.abs(targetY - currentY) < 0.002);
      if (!settled) start();
    };

    const updateTarget = (event: PointerEvent) => {
      const bounds = element.getBoundingClientRect();
      targetX = ((event.clientX - bounds.left) / bounds.width - 0.5) * 2;
      targetY = ((event.clientY - bounds.top) / bounds.height - 0.5) * 2;
      start();
    };
    const resetTarget = () => {
      targetX = 0;
      targetY = 0;
      start();
    };

    const handleResize = () => {
      element.dataset.resizing = "true";
      stop();
      window.clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(() => {
        element.dataset.resizing = "false";
        targetX = 0;
        targetY = 0;
        currentX = 0;
        currentY = 0;
        element.style.setProperty("--orbit-pointer-x", "0");
        element.style.setProperty("--orbit-pointer-y", "0");
      }, 180);
    };
    const handleVisibility = () => {
      if (document.visibilityState === "hidden") stop();
      else start();
    };

    element.addEventListener("pointermove", updateTarget, { passive: true });
    element.addEventListener("pointerleave", resetTarget, { passive: true });
    window.addEventListener("resize", handleResize, { passive: true });
    document.addEventListener("visibilitychange", handleVisibility);
    window.addEventListener("blur", resetTarget, { passive: true });
    element.dataset.resizing = "false";

    return () => {
      element.removeEventListener("pointermove", updateTarget);
      element.removeEventListener("pointerleave", resetTarget);
      window.removeEventListener("resize", handleResize);
      document.removeEventListener("visibilitychange", handleVisibility);
      window.removeEventListener("blur", resetTarget);
      window.clearTimeout(resizeTimer);
      delete element.dataset.resizing;
      stop();
    };
  }, [paused, quiet]);

  return ref;
}
