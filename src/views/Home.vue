<template>
  <main id="main-content" class="page" tabindex="-1">
    <HeroSection />

    <!--
      Casos y trayectoria, en un solo bloque.

      Eran dos secciones seguidas contando lo mismo: Alegra, Global e-Health y
      M&T aparecían con narrativa completa en `cases` y otra vez, casi con el
      mismo texto, en `experience`. Ahora el caso de estudio se queda con la
      historia y el timeline pasa a una línea por puesto que enlaza hacia él.

      El `id="experience"` vive dentro de ExperienceWork para que el enlace del
      menú y el scroll spy sigan funcionando sin cambios.
    -->
    <section id="cases" class="section section-alt">
      <CaseStudies />
      <BaseContainer>
        <ExperienceWork />
      </BaseContainer>
    </section>

    <!--
      Tech Stack retirado del recorrido (el componente y sus datos siguen ahí:
      para recuperarlo basta descomentar este bloque y su import).

      Duplicaba la sección Skills — las mismas tecnologías contadas dos veces —
      a cambio de ~1.600 px de scroll y 36 peticiones a cdn.simpleicons.org, un
      tercero del que dependía que la sección se viera completa. Skills dice lo
      mismo agrupado por competencia, que es lo que se contrata.
    -->
    <!-- <section id="technologies" class="section">
      <BaseContainer>
        <Tecnologies />
      </BaseContainer>
    </section> -->

    <SkillsSection />

    <section id="process" class="section section-alt">
      <ProcessSection />
    </section>

    <section id="projects" class="section">
      <BaseContainer>
        <SectionHeading
          :eyebrow="t(ui.projects.eyebrow)"
          :title="t(ui.projects.title)"
          :subtitle="t(ui.projects.subtitle)"
        />
        <ProjectsCoverflow />
      </BaseContainer>
    </section>

    <!-- Se oculta automáticamente hasta que haya testimonios reales -->
    <section v-if="testimonials.length" id="testimonials" class="section section-alt">
      <Testimonials />
    </section>

    <section id="about" class="section">
      <BaseContainer>
        <SectionHeading
          :eyebrow="t(ui.about.eyebrow)"
          :title="t(ui.about.title)"
          :subtitle="t(ui.about.subtitle)"
        />
        <div class="about-grid">
          <figure v-reveal class="about-portrait">
            <img
              :src="profile.image.src"
              :srcset="profile.image.srcset"
              sizes="(min-width: 1024px) 352px, (min-width: 640px) 448px, 90vw"
              :alt="t(profile.image.alt)"
              width="768"
              height="1152"
              loading="lazy"
              decoding="async"
            />
            <PortraitReveal />
            <figcaption>
              <span class="about-name">{{ profile.name }}</span>
              <span>{{ t(profile.role) }} · {{ profile.location }}</span>
            </figcaption>
          </figure>

          <div class="about-cards">
            <AboutCard
              v-for="(item, key) in aboutCards"
              :key="key"
              v-reveal="key * 90"
              :card="item"
            />
          </div>
        </div>
      </BaseContainer>
    </section>

    <ContactSection />
  </main>
</template>

<script setup lang="ts">
import AboutCard from "@/components/home/Section.vue";
import CaseStudies from "@/components/home/CaseStudies.vue";
import ProjectsCoverflow from "@/components/home/ProjectsCoverflow.vue";
import ContactSection from "@/components/home/ContactSection.vue";
import ExperienceWork from "@/components/home/ExperienceWork.vue";
import HeroSection from "@/components/home/HeroSection.vue";
import PortraitReveal from "@/components/home/PortraitReveal.vue";
import ProcessSection from "@/components/home/ProcessSection.vue";
import SkillsSection from "@/components/home/SkillsSection.vue";
import Testimonials from "@/components/home/Testimonials.vue";
import BaseContainer from "@/components/ui/BaseContainer.vue";
import SectionHeading from "@/components/ui/SectionHeading.vue";
// import Tecnologies from "@/components/shared/Tecnologies.vue";
import { t } from "@/i18n";
import { ui } from "@/i18n/ui";
import { CardItems } from "@/data/data";
import { profile } from "@/data/site";
import { testimonials } from "@/data/testimonials";

const aboutCards = CardItems;
</script>

<style scoped lang="postcss">
.page {
  @apply bg-gray-50 dark:bg-gray-950 text-gray-800 dark:text-gray-100;
}


.about-grid {
  @apply mt-10 grid grid-cols-1 lg:grid-cols-[22rem_minmax(0,1fr)] gap-6 lg:gap-8;
}
.about-cards {
  @apply grid gap-6;
}
.about-portrait {
  @apply relative w-full max-w-md mx-auto overflow-hidden rounded-3xl shadow-xl
         ring-1 ring-gray-200 dark:ring-gray-800 aspect-[4/5] lg:aspect-auto lg:min-h-full;
}
.about-portrait img {
  @apply absolute inset-0 w-full h-full object-cover object-top;
}
.about-portrait figcaption {
  @apply pointer-events-none absolute inset-x-0 bottom-0 flex flex-col p-6 pt-20 text-sm text-gray-200
         bg-gradient-to-t from-gray-950/90 to-transparent;
}
.about-name {
  @apply text-xl font-bold text-white;
}
</style>
