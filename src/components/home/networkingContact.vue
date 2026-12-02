<script setup lang="ts">
import { useEmailFallback } from "@/composables/useEmailFallback";
import { contact, profile } from "@/data/site";
import { Github, Linkedin, Mail, MessageCircle } from "lucide-vue-next";
import type { Component } from "vue";

interface SocialItem {
  label: string;
  /** Lo que se ve bajo el nombre: la dirección, el número o el usuario. */
  detail: string;
  href: string;
  icon: Component;
  accent: string;
  /** Marca el enlace de correo: no abre pestaña y copia la dirección. */
  isEmail?: boolean;
}

const { copyEmail } = useEmailFallback();

const whatsappHref = `https://wa.me/${contact.phone}?text=${encodeURIComponent(
  contact.whatsappText
)}`;

const items: SocialItem[] = [
  {
    label: "WhatsApp",
    detail: contact.phone.replace(/^(\d{2})(\d{3})(\d{3})(\d{4})$/, "+$1 $2 $3 $4"),
    href: whatsappHref,
    icon: MessageCircle,
    accent: "hover:text-emerald-600 dark:hover:text-emerald-400",
  },
  {
    label: "LinkedIn",
    detail: profile.name,
    href: contact.linkedin,
    icon: Linkedin,
    accent: "hover:text-primary-600 dark:hover:text-primary-400",
  },
  {
    label: "GitHub",
    detail: `@${contact.github.split("/").pop()}`,
    href: contact.github,
    icon: Github,
    accent: "hover:text-gray-900 dark:hover:text-white",
  },
  {
    label: "Email",
    detail: contact.email,
    href: `mailto:${contact.email}`,
    icon: Mail,
    accent: "hover:text-rose-600 dark:hover:text-rose-400",
    isEmail: true,
  },
];
</script>

<template>
  <div class="mt-10 grid grid-cols-1 sm:grid-cols-2 gap-4 text-left">
    <a
      v-for="item in items"
      :key="item.label"
      :href="item.href"
      :target="item.isEmail ? undefined : '_blank'"
      rel="noopener noreferrer"
      class="social-link"
      :class="item.accent"
      @click="item.isEmail && copyEmail()"
    >
      <component :is="item.icon" :size="24" class="shrink-0" />
      <span class="min-w-0">
        <span class="social-label">{{ item.label }}</span>
        <span class="social-detail">{{ item.detail }}</span>
      </span>
    </a>
  </div>
</template>

<style scoped lang="postcss">
.social-link {
  @apply flex items-center gap-4 px-5 py-4 rounded-2xl no-underline
         bg-white dark:bg-gray-800
         border border-gray-200 dark:border-gray-700
         text-gray-500 dark:text-gray-400
         shadow-sm hover:shadow-md hover:-translate-y-0.5
         transition-all duration-300;
}
.social-label {
  @apply block font-semibold text-gray-900 dark:text-white;
}
.social-detail {
  @apply block text-sm truncate text-gray-600 dark:text-gray-400;
}
</style>
