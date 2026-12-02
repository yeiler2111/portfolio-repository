<script setup lang="ts">
import { t } from "@/i18n";
import { profile } from "@/data/site";

// isDarkMode se conserva por compatibilidad; el tema se resuelve con clases `dark:`.
defineProps<{ isDarkMode?: boolean }>();
</script>

<template>
  <span class="logo">
    <!-- Cubo cuyas aristas forman una Y. Misma geometría que public/favicon.svg. -->
    <svg class="logo-mark" viewBox="0 0 64 64" aria-hidden="true">
      <path class="fill-primary-400" d="M32 3 54.5 16 32 29 9.5 16Z" />
      <path class="fill-primary-500" d="M6.5 21 29 34V60L6.5 47Z" />
      <path class="fill-secondary-600" d="M57.5 21 35 34V60L57.5 47Z" />
    </svg>
    <span class="logo-text">
      <span class="logo-name">{{ profile.name }}</span>
      <span class="logo-role">{{ t(profile.role) }}</span>
    </span>
  </span>
</template>

<style scoped lang="postcss">
.logo {
  @apply inline-flex items-center gap-2.5;
}

.logo-mark {
  @apply shrink-0 w-9 h-9;
}

.logo-text {
  @apply flex flex-col leading-none;
}
.logo-name {
  @apply text-sm font-extrabold text-gray-900 dark:text-white;
}
.logo-role {
  @apply mt-0.5 text-[11px] font-medium text-gray-500 dark:text-gray-400 whitespace-nowrap;
}
/* En teléfonos estrechos no caben el cargo y el botón de contacto. */
@media (max-width: 379px) {
  .logo-role {
    @apply hidden;
  }
}
</style>
