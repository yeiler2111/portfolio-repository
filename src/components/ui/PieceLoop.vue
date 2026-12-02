<template>
  <img
    ref="imgRef"
    :src="current"
    :srcset="isLoop ? undefined : srcset"
    decoding="async"
    @load="isLoop && emit('start')"
  />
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
  /**
   * Empieza el bucle desde el primer cuadro cada vez que la pieza vuelve a verse,
   * y avisa con `start`. Para cuando hay algo fuera de la imagen que va a compás.
   */
  synced?: boolean;
}>();
const emit = defineEmits<{ start: [] }>();

const imgRef = ref<HTMLImageElement | null>(null);
const current = ref(props.src);
const isLoop = ref(false);
let observer: IntersectionObserver | null = null;
let unmounted = false;

let blob: Blob | null = null;
let loading = false;

const show = (src: string): void => {
  if (current.value.startsWith("blob:")) URL.revokeObjectURL(current.value);
  isLoop.value = true;
  current.value = src;
};

/** Una URL nueva es una animación nueva: la misma URL seguiría por donde iba. */
const restart = (): void => {
  if (blob && !unmounted) show(URL.createObjectURL(blob));
};

const loadLoop = async (): Promise<void> => {
  if (loading) return;
  loading = true;
  const url = window.matchMedia("(min-width: 641px)").matches ? props.loopLarge : props.loopSmall;
  const loop = new Image();
  loop.src = url;
  try {
    await loop.decode();
    if (props.synced) {
      const response = await fetch(url);
      if (!response.ok) return;
      blob = await response.blob();
    }
  } catch {
    return;
  }
  if (unmounted) return;
  if (blob) restart();
  else show(loop.src);
};

const onVisibility = (): void => {
  if (!document.hidden) restart();
};

const watchViewport = (): void => {
  if (!imgRef.value) return;
  observer = new IntersectionObserver(
    (entries) => {
      if (!entries[entries.length - 1].isIntersecting) return;
      if (!props.synced) observer?.disconnect();
      if (blob) restart();
      else loadLoop();
    },
    { rootMargin: props.synced ? "0px" : "300px 0px" }
  );
  if (props.synced) document.addEventListener("visibilitychange", onVisibility);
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
  document.removeEventListener("visibilitychange", onVisibility);
  if (current.value.startsWith("blob:")) URL.revokeObjectURL(current.value);
});
</script>
