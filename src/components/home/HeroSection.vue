<template>
  <section v-spotlight class="hero" aria-label="Presentación">
    <!-- Fondo decorativo sutil -->
    <div class="hero-glow" aria-hidden="true"></div>

    <div class="hero-inner container-page">
      <!--
        Contenido. Nada por encima de la línea de flotación lleva `v-reveal`:
        esa directiva arranca en opacity 0 y anima al entrar en viewport, y
        aplicada al <h1> retrasaba el propio elemento LCP (120 ms de delay más
        600 ms de transición). El texto del hero ya está visible al pintar; la
        animación de entrada se reserva para lo que está más abajo.
      -->
      <div class="hero-content">
        <span v-if="profile.available" class="status-badge">
          <span class="status-dot"></span>
          {{ t(ui.hero.available) }}
        </span>

        <p class="hero-greeting">{{ t(ui.hero.greeting) }}</p>

        <h1 class="hero-title">
          <span class="hero-name">{{ profile.name }}</span>
          <span class="hero-role text-gradient">{{ t(profile.role) }}</span>
        </h1>

        <p class="hero-focus">{{ t(profile.focus) }}</p>

        <p class="hero-tagline">{{ t(profile.tagline) }}</p>

        <HeroStats />

        <div class="hero-actions">
          <BaseButton href="#contact" size="lg" @click.prevent="scrollToSection('contact')">
            <template #icon-left><Mail :size="20" /></template>
            {{ t(ui.hero.contact) }}
          </BaseButton>

          <div ref="cvRef" class="sm:relative">
            <BaseButton variant="outline" size="lg" @click="cvMenuOpen = !cvMenuOpen">
              <template #icon-left><Download :size="20" /></template>
              {{ t(ui.hero.downloadCV) }}
              <template #icon-right>
                <ChevronDown
                  :size="16"
                  :class="['transition-transform', cvMenuOpen && 'rotate-180']"
                />
              </template>
            </BaseButton>

            <!--
              Es una lista de enlaces de descarga, no un menú de aplicación.
              Llevaba role="menu"/role="menuitem", que le promete al lector de
              pantalla navegación con flechas y foco atrapado: nada de eso
              estaba implementado. Una <ul> de enlaces se anuncia bien y
              funciona con Tab sin código extra.
            -->
            <transition name="fade-down">
              <ul v-if="cvMenuOpen" class="cv-dropdown">
                <li v-for="cv in resumes" :key="cv.label">
                <a
                  :href="t(cv.href)"
                  :download="t(cv.filename)"
                  class="cv-item"
                  @click="cvMenuOpen = false"
                >
                  <span class="cv-item-icon"><FileText :size="18" /></span>
                  <span class="cv-item-body">
                    <span class="cv-item-label">{{ cv.label }}</span>
                    <span class="cv-item-desc">{{ t(cv.description) }}</span>
                  </span>
                  <Download :size="16" class="cv-item-arrow" />
                </a>
                </li>
              </ul>
            </transition>
          </div>

          <button type="button" class="hero-cases" @click="scrollToCases">
            {{ t(ui.hero.viewCases) }}
            <ArrowRight :size="18" />
          </button>
        </div>
      </div>

      <!-- Pieza 3D con las capas del stack -->
      <div class="hero-media">
        <div class="media-halo" aria-hidden="true"></div>
        <div class="stack">
          <PieceLoop
            src="/img/3d/hero-900.webp"
            srcset="/img/3d/hero-480.webp 480w, /img/3d/hero-900.webp 900w"
            loop-small="/img/3d/hero-loop-440.avif"
            loop-large="/img/3d/hero-loop-600.avif"
            sizes="(min-width: 1024px) 420px, 85vw"
            width="900"
            height="899"
            alt=""
            fetchpriority="high"
            class="stack-img"
            synced
            @start="loopRun++"
          />
        </div>

        <!-- Qué es cada capa, en el mismo orden vertical que la pieza. -->
        <!-- La clave reinicia las animaciones a la vez que el bucle. -->
        <ul :key="loopRun" class="layers" :class="{ 'layers--live': loopRun }">
          <li v-for="layer in stackLayers" :key="layer.id" class="layer">
            <span class="layer-title">{{ t(layer.title) }}</span>
            <span class="layer-desc">{{ t(layer.description) }}</span>
            <span class="layer-tech">{{ layer.tech }}</span>
          </li>
        </ul>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import BaseButton from "@/components/ui/BaseButton.vue";
import PieceLoop from "@/components/ui/PieceLoop.vue";
import { t } from "@/i18n";
import { ui } from "@/i18n/ui";
import { profile, resumes, stackLayers } from "@/data/site";
import { scrollToSection } from "@/utils/scroll";
import { ArrowRight, ChevronDown, Download, FileText, Mail } from "lucide-vue-next";
import { onBeforeUnmount, onMounted, ref } from "vue";
import HeroStats from "./HeroStats.vue";

/** Cuántas veces ha arrancado el bucle del hero; 0 = solo imagen fija. */
const loopRun = ref(0);

const cvMenuOpen = ref(false);
const cvRef = ref<HTMLElement | null>(null);

/** Scroll suave a la sección de casos. */
const scrollToCases = (): void => {
  scrollToSection("cases");
};

/** Cierra el dropdown al hacer click fuera. */
const handleClickOutside = (e: MouseEvent) => {
  if (cvRef.value && !cvRef.value.contains(e.target as Node)) {
    cvMenuOpen.value = false;
  }
};

onMounted(() => document.addEventListener("click", handleClickOutside));
onBeforeUnmount(() => document.removeEventListener("click", handleClickOutside));
</script>

<style scoped lang="postcss">
.hero {
  @apply relative flex items-center min-h-screen overflow-x-clip pt-28 sm:pt-32 pb-16;
}

.hero-glow {
  @apply absolute inset-0 -z-10 pointer-events-none;
  background:
    radial-gradient(60% 50% at 15% 20%, rgb(var(--color-primary-500) / 0.1), transparent 70%),
    radial-gradient(50% 50% at 85% 30%, rgb(var(--color-secondary-500) / 0.1), transparent 70%);
}

/* ============================================================
   Escritorio: el fondo del hero reacciona
   ============================================================ */
@media (min-width: 1024px) and (hover: hover) and (pointer: fine) {
  @media (prefers-reduced-motion: no-preference) {
    /*
     * Los dos halos derivan con el cursor. El desplazamiento se queda en un
     * 12 % del recorrido a proposito: lo justo para que el fondo respire y
     * acompane al raton sin convertirse en el protagonista de una zona que
     * tiene que leerse, no mirarse.
     *
     * `--mx`/`--my` las publica `v-spotlight` en la seccion; el 50 % de
     * respaldo mantiene los halos en su sitio original mientras el cursor no
     * ha entrado, asi que no hay salto en el primer movimiento.
     *
     * Se usa la propiedad `translate` y no `transform`, y no es un capricho:
     * el parallax de mas abajo anima `transform`, y una animacion gana siempre
     * a una declaracion. Escritas las dos en la misma propiedad, el efecto de
     * cursor no llegaria a verse nunca. `translate` se compone aparte, asi que
     * los dos movimientos conviven.
     */
    .hero-glow {
      translate: calc((var(--mx, 50%) - 50%) * 0.12)
        calc((var(--my, 50%) - 50%) * 0.12);
      transition: translate 600ms cubic-bezier(0.16, 1, 0.3, 1);
    }
  }
}

/*
 * Parallax al bajar: el fondo sube mas despacio que el contenido. Va con
 * `scroll()` y no con `view()` porque el hero ocupa el viewport entero y su
 * propio recorrido de entrada no existe: lo que interesa es el scroll de la
 * pagina.
 */
@media (min-width: 1024px) {
  @supports (animation-timeline: scroll()) {
    @media (prefers-reduced-motion: no-preference) {
      .hero-glow {
        animation: hero-parallax linear both;
        animation-timeline: scroll(root block);
        animation-range: 0 90vh;
      }
    }
  }
}

@keyframes hero-parallax {
  to {
    transform: translate3d(0, 14%, 0) scale(1.06);
    opacity: 0.55;
  }
}
.dark .hero-glow {
  background:
    radial-gradient(60% 50% at 15% 20%, rgb(var(--color-primary-500) / 0.16), transparent 70%),
    radial-gradient(50% 50% at 85% 30%, rgb(var(--color-secondary-500) / 0.14), transparent 70%);
}

.hero-inner {
  @apply grid grid-cols-1 lg:grid-cols-2 items-center gap-12 xl:gap-8 xl:grid-cols-[1fr_1.08fr];
}

/* --- Contenido --- */
.hero-content {
  /*
    El texto va primero también en móvil. Antes era `order-2`, así que la
    primera pantalla completa en un teléfono era solo la foto: el nombre, el
    pitch y los CTA empezaban ~650 px más abajo. La mayoría del tráfico que
    llega desde LinkedIn es móvil.
  */
  @apply order-1 text-center lg:text-left;
}

.status-badge {
  @apply inline-flex items-center gap-2 mb-6
         px-3.5 py-1.5 rounded-full
         bg-success/10 border border-success/20
         text-sm font-medium text-emerald-700 dark:text-emerald-400;
}
.status-dot {
  @apply w-2 h-2 rounded-full bg-success;
  box-shadow: 0 0 0 3px rgb(var(--color-success) / 0.2);
}

.hero-greeting {
  @apply text-lg font-medium text-gray-500 dark:text-gray-400 mb-2;
}

.hero-title {
  @apply flex flex-col gap-1;
}
.hero-name {
  @apply text-5xl sm:text-6xl lg:text-7xl font-extrabold leading-none
         text-gray-900 dark:text-white;
}
.hero-role {
  /* text-gradient recorta el fondo a la caja: sin este aire se corta la "g". */
  padding-bottom: 0.15em;
  @apply text-3xl sm:text-4xl lg:text-5xl font-bold leading-tight;
}

.hero-focus {
  @apply mt-3 inline-flex items-center gap-2
         text-sm font-semibold uppercase tracking-wide
         text-gray-500 dark:text-gray-400;
}

.hero-tagline {
  @apply mt-4 max-w-xl mx-auto lg:mx-0
         text-lg leading-relaxed text-gray-600 dark:text-gray-400;
}

.hero-actions {
  @apply relative mt-8 flex flex-wrap items-center justify-center lg:justify-start gap-4;
}

.hero-cases {
  @apply inline-flex items-center gap-1.5 px-2 py-1
         text-base font-semibold text-primary-600 dark:text-primary-400
         hover:gap-2.5 transition-all cursor-pointer;
}

/* --- Dropdown CV --- */
/* En móvil se centra en la fila de botones: anclado al suyo se salía de la pantalla. */
.cv-dropdown {
  @apply absolute inset-x-0 mx-auto sm:right-auto sm:mx-0 mt-2 w-[19rem] max-w-full sm:max-w-none p-1.5 text-left
         card shadow-xl z-20 list-none;
}
.cv-item {
  @apply no-underline;
  @apply flex items-center gap-3 w-full px-3 py-2.5 rounded-xl
         text-left text-gray-700 dark:text-gray-200
         hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors;
}
.cv-item-icon {
  @apply grid place-items-center shrink-0 w-9 h-9 rounded-lg
         bg-primary-500/10 text-primary-600 dark:text-primary-400;
}
.cv-item-body {
  @apply flex-1 min-w-0 flex flex-col;
}
.cv-item-label {
  @apply text-sm font-semibold leading-tight;
}
.cv-item-desc {
  @apply text-xs text-gray-500 dark:text-gray-400 leading-snug;
}
.cv-item-arrow {
  @apply shrink-0 text-gray-400 dark:text-gray-500;
}

.fade-down-enter-active,
.fade-down-leave-active {
  transition: all 0.18s ease;
}
.fade-down-enter-from,
.fade-down-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

/* --- Imagen --- */
.hero-media {
  @apply order-2 relative flex flex-col items-center gap-12
         xl:flex-row xl:items-stretch xl:justify-end xl:gap-8 xl:-mr-10;
}
.stack {
  @apply relative w-full max-w-[21rem] sm:max-w-md;
}
@media (min-width: 1024px) {
  /* La pieza entera cabe también en portátiles de poca altura. */
  .stack {
    max-width: min(26rem, calc((100vh - 9rem) * 0.9));
  }
}
.stack-img {
  @apply w-full h-auto;
}

.layers {
  @apply grid grid-cols-1 sm:grid-cols-3 gap-3 w-full max-w-md lg:max-w-lg list-none;
}
.layer {
  @apply relative flex flex-col pl-4 text-left border-l-2 border-primary-500;
}
.layer-title {
  @apply text-base font-bold leading-tight text-gray-900 dark:text-white;
}
.layer-desc {
  @apply text-sm leading-snug text-gray-600 dark:text-gray-300;
}
.layer-tech {
  @apply mt-0.5 text-xs font-semibold text-primary-600 dark:text-primary-400;
}

/*
 * Cada capa se enciende cuando la petición pasa por ella. Son los tiempos de
 * `request()` en assets-source/3d/scene.py: bucle de 10 s (200 cuadros a 20 fps).
 */
.layers--live .layer {
  animation: layer-ui 10s linear infinite;
}
.layers--live .layer:nth-child(2) {
  animation-name: layer-api;
}
.layers--live .layer:nth-child(3) {
  animation-name: layer-cloud;
}
@keyframes layer-ui {
  0%, 54%, 89%, 100% { opacity: 1; }
  56%, 86% { opacity: 0.4; }
}
@keyframes layer-api {
  0%, 42%, 55%, 75%, 98%, 100% { opacity: 1; }
  44%, 53%, 78%, 96% { opacity: 0.4; }
}
@keyframes layer-cloud {
  0%, 42%, 76%, 85%, 98%, 100% { opacity: 1; }
  44%, 74%, 88%, 96% { opacity: 0.4; }
}

/* En pantallas anchas cada texto queda a la altura de su capa, unido por una línea. */
@media (min-width: 1280px) {
  .layers {
    @apply relative block w-44 shrink-0;
  }
  .layer {
    @apply absolute left-0 w-full pl-0 border-l-0;
    transform: translateY(-0.7rem);
  }
  .layer::before {
    content: "";
    @apply absolute right-full mr-2 h-px w-12
           bg-gradient-to-r from-transparent to-primary-500;
    top: 0.7rem;
  }
  .layer:nth-child(1) {
    top: 22%;
  }
  .layer:nth-child(2) {
    top: 52%;
  }
  .layer:nth-child(3) {
    top: 79%;
  }
}

/* Portátiles con poca altura útil: el hero se compacta para caber entero. */
@media (min-width: 1024px) and (max-height: 720px) {
  .hero {
    @apply pt-20 pb-6;
  }
  .status-badge {
    @apply mb-3;
  }
  .hero-greeting {
    @apply text-base mb-1;
  }
  .hero-name {
    @apply text-5xl;
  }
  .hero-role {
    @apply text-3xl;
  }
  .hero-focus {
    @apply mt-1;
  }
  .hero-tagline {
    @apply mt-2 text-base;
  }
  .hero-content :deep(.hero-stats) {
    @apply mt-4;
  }
  .hero-actions {
    @apply mt-5;
  }
}

.media-halo {
  @apply absolute inset-0 -z-10 rounded-full blur-3xl
         bg-gradient-to-br from-primary-500/25 to-secondary-500/20;
}

@media (max-width: 640px) {
  .hero-name {
    @apply text-4xl;
  }
  .hero-role {
    @apply text-2xl;
  }
}
</style>
