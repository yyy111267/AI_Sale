<script setup lang="ts">
import { cn } from '@/utils'

const props = defineProps<{
  modelValue?: string | number
  class?: string
}>()

const emit = defineEmits(['update:modelValue'])
</script>

<template>
  <input
    :value="modelValue"
    @input="emit('update:modelValue', ($event.target as HTMLInputElement).value)"
    :class="cn('flex h-10 w-full rounded-lg border border-border-default bg-white px-3 py-2 text-sm placeholder:text-text-tertiary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-primary focus-visible:border-transparent disabled:cursor-not-allowed disabled:opacity-50 transition-all duration-200', props.class)"
    v-bind="$attrs"
  />
</template>
