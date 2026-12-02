/** Si tiene sentido descargar y reproducir animaciones pesadas en este dispositivo. */
export const canAnimate = (): boolean => {
  const { connection } = navigator as Navigator & { connection?: { saveData?: boolean } };
  return (
    typeof IntersectionObserver !== "undefined" &&
    !window.matchMedia("(prefers-reduced-motion: reduce)").matches &&
    !connection?.saveData
  );
};
