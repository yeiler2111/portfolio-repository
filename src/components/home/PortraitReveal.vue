<template>
  <img
    v-if="src"
    :src="src"
    alt=""
    aria-hidden="true"
    class="portrait-wall"
    :class="{ 'is-playing': playing }"
    @load="onLoad"
  />
  <span ref="probe" class="portrait-probe" @pointerenter="play"></span>
</template>

<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from "vue";
import { canAnimate } from "@/utils/motion";

/**
 * La foto se convierte en un muro de piezas 3D y vuelve a ser la foto.
 *
 * El primer cuadro y el último coinciden con la imagen de debajo, así que la
 * animación entra y sale sin corte. Suena una vez al verse y otra al pasar el
 * cursor o tocarla. Si no carga, queda la foto.
 */
const URL_LOOP = "/img/3d/portrait-wall.avif";
/** 100 cuadros a 20 fps; se retira justo antes de que el AVIF vuelva a empezar. */
const DURATION = 4850;

const probe = ref<HTMLElement | null>(null);
const src = ref("");
const playing = ref(false);
let blob: Blob | null = null;
let seen = false;
let timer = 0;
let near: IntersectionObserver | null = null;
let visible: IntersectionObserver | null = null;

const play = (): void => {
  if (!blob || playing.value) return;
  if (src.value) URL.revokeObjectURL(src.value);
  // Una URL nueva arranca la animación desde el primer cuadro.
  src.value = URL.createObjectURL(blob);
};

const onLoad = (): void => {
  playing.value = true;
  window.clearTimeout(timer);
  timer = window.setTimeout(() => (playing.value = false), DURATION);
};

const load = async (): Promise<void> => {
  try {
    const response = await fetch(URL_LOOP);
    if (!response.ok) return;
    blob = await response.blob();
    if (seen) play();
  } catch {
    // Sin red queda la foto.
  }
};

onMounted(() => {
  if (!canAnimate() || !probe.value) return;
  near = new IntersectionObserver(
    ([entry]) => {
      if (!entry.isIntersecting) return;
      near?.disconnect();
      load();
    },
    { rootMargin: "800px 0px" }
  );
  visible = new IntersectionObserver(
    ([entry]) => {
      if (!entry.isIntersecting) return;
      visible?.disconnect();
      seen = true;
      play();
    },
    { threshold: 0.45 }
  );
  near.observe(probe.value);
  visible.observe(probe.value);
});

onBeforeUnmount(() => {
  near?.disconnect();
  visible?.disconnect();
  window.clearTimeout(timer);
  if (src.value) URL.revokeObjectURL(src.value);
});
</script>

<style scoped lang="postcss">
.portrait-wall {
  @apply absolute inset-0 w-full h-full object-cover object-top opacity-0 transition-opacity duration-200;
}
.portrait-wall.is-playing {
  @apply opacity-100;
}
.portrait-probe {
  @apply absolute inset-0;
}
</style>
