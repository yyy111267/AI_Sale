<script setup lang="ts">
import { cn } from '@/utils'

const props = defineProps<{
  class?: string
}>()
</script>

<template>
  <div
    :class="cn('rounded-xl border border-border-default bg-white text-text-primary shadow-sm transition-all duration-300 hover:shadow-lg hover:-translate-y-1', props.class)"
  >
    <slot />
  </div>
</template>
