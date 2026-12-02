<template>
  <img ref="imgRef" :src="current" :srcset="isLoop ? undefined : srcset" decoding="async" />
</template>

<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from "vue";

/**
 * Render 3D que empieza como imagen fija y pasa a su bucle animado.
 *
 * El bucle se pide solo cuando la pieza se acerca al viewport y la página ya
 * cargó, y entra ya decodificado: no compite con el LCP, no parpadea y quien no
 * llega a una sección no descarga su animación. Con movimiento reducido, ahorro
 * de datos o sin AVIF animado se queda la imagen fija.
 */
const props = defineProps<{
  src: string;
  srcset?: string;
  /** Bucle para pantallas de hasta 640 px, y para el resto. */
  loopSmall: string;
  loopLarge: string;
}>();

const imgRef = ref<HTMLImageElement | null>(null);
const current = ref(props.src);
const isLoop = ref(false);
let observer: IntersectionObserver | null = null;
let unmounted = false;

const loadLoop = async (): Promise<void> => {
  const loop = new Image();
  loop.src = window.matchMedia("(min-width: 641px)").matches ? props.loopLarge : props.loopSmall;
  try {
    await loop.decode();
  } catch {
    return;
  }
  if (unmounted) return;
  isLoop.value = true;
  current.value = loop.src;
};

const watchViewport = (): void => {
  if (!imgRef.value) return;
  observer = new IntersectionObserver(
    (entries) => {
      if (!entries.some((e) => e.isIntersecting)) return;
      observer?.disconnect();
      loadLoop();
    },
    { rootMargin: "300px 0px" }
  );
  observer.observe(imgRef.value);
};

onMounted(() => {
  const { connection } = navigator as Navigator & { connection?: { saveData?: boolean } };
  if (
    typeof IntersectionObserver === "undefined" ||
    window.matchMedia("(prefers-reduced-motion: reduce)").matches ||
    connection?.saveData
  ) {
    return;
  }
  if (document.readyState === "complete") watchViewport();
  else window.addEventListener("load", watchViewport, { once: true });
});

onBeforeUnmount(() => {
  unmounted = true;
  observer?.disconnect();
  window.removeEventListener("load", watchViewport);
});
</script>
