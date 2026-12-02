<template>
  <img
    ref="imgRef"
    :src="current"
    :srcset="isLoop ? undefined : srcset"
    decoding="async"
    :style="armed ? { opacity: 0 } : undefined"
    @load="onLoad"
  />
</template>

<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from "vue";
import { canAnimate } from "@/utils/motion";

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
  /** Armado de la pieza: suena una vez al entrar en pantalla y da paso al bucle. */
  introSmall?: string;
  introLarge?: string;
}>();

/** 44 cuadros a 20 fps; el archivo sostiene el último medio segundo más, de margen. */
const INTRO_MS = 2300;
const isWide = (): boolean => window.matchMedia("(min-width: 641px)").matches;
const emit = defineEmits<{ start: [] }>();

const imgRef = ref<HTMLImageElement | null>(null);
const current = ref(props.src);
const isLoop = ref(false);
/** Armado listo y pieza aún fuera de pantalla: se oculta para no destripar la entrada. */
const armed = ref(false);
let introObserver: IntersectionObserver | null = null;
let introTimer = 0;
let afterIntro = "";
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

const onLoad = (): void => {
  if (afterIntro) {
    const next = afterIntro;
    afterIntro = "";
    introTimer = window.setTimeout(() => show(next), INTRO_MS);
  } else if (isLoop.value) emit("start");
};

/** Solo si la pieza no se ha visto todavía: si ya está a la vista, pasa directo al bucle. */
const armIntro = (intro: string, loop: string): boolean => {
  const el = imgRef.value;
  if (!el || el.getBoundingClientRect().top < window.innerHeight) return false;
  armed.value = true;
  introObserver = new IntersectionObserver(
    ([entry]) => {
      if (!entry.isIntersecting) return;
      introObserver?.disconnect();
      afterIntro = loop;
      show(intro);
      armed.value = false;
    },
    { threshold: 0.35 }
  );
  introObserver.observe(el);
  return true;
};

const loadLoop = async (): Promise<void> => {
  if (loading) return;
  loading = true;
  const url = isWide() ? props.loopLarge : props.loopSmall;
  const introUrl = isWide() ? props.introLarge : props.introSmall;
  const loop = new Image();
  loop.src = url;
  try {
    await loop.decode();
    if (props.synced) {
      const response = await fetch(url);
      if (!response.ok) return;
      blob = await response.blob();
    }
    if (introUrl) {
      const intro = new Image();
      intro.src = introUrl;
      // Sin armado la pieza sigue teniendo su bucle.
      const ready = await intro.decode().then(() => true, () => false);
      if (unmounted || (ready && armIntro(intro.src, loop.src))) return;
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
    { rootMargin: props.synced ? "0px" : props.introLarge ? "900px 0px" : "300px 0px" }
  );
  if (props.synced) document.addEventListener("visibilitychange", onVisibility);
  observer.observe(imgRef.value);
};

onMounted(() => {
  if (!canAnimate()) return;
  if (document.readyState === "complete") watchViewport();
  else window.addEventListener("load", watchViewport, { once: true });
});

onBeforeUnmount(() => {
  unmounted = true;
  observer?.disconnect();
  introObserver?.disconnect();
  window.clearTimeout(introTimer);
  window.removeEventListener("load", watchViewport);
  document.removeEventListener("visibilitychange", onVisibility);
  if (current.value.startsWith("blob:")) URL.revokeObjectURL(current.value);
});
</script>
