<script setup lang="ts">
import { cva, type VariantProps } from 'class-variance-authority'
import { cn } from '@/utils'

const buttonVariants = cva(
  'inline-flex items-center justify-center rounded-lg text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-primary disabled:pointer-events-none disabled:opacity-50',
  {
    variants: {
      variant: {
        primary: 'bg-brand-primary text-white hover:bg-brand-primary-light shadow-sm hover:shadow-lg hover:-translate-y-0.5 active:translate-y-0 active:shadow-sm',
        secondary: 'bg-white text-text-secondary border border-border-default hover:bg-stone-50 hover:text-brand-primary hover:border-brand-primary shadow-sm hover:shadow-md hover:-translate-y-0.5',
        outline: 'border border-stone-300 bg-transparent hover:bg-stone-100 hover:text-stone-900',
        ghost: 'hover:bg-stone-100 hover:text-stone-900',
        link: 'text-brand-primary underline-offset-4 hover:underline',
        danger: 'bg-red-50 text-error border border-red-200 hover:bg-red-100 hover:border-error shadow-sm hover:shadow-md',
        text: 'bg-transparent text-stone-500 hover:text-stone-900 hover:bg-stone-100',
      },
      size: {
        default: 'h-10 px-4 py-2',
        sm: 'h-9 rounded-md px-3 text-xs',
        lg: 'h-11 rounded-md px-8 text-base',
        icon: 'h-10 w-10',
      },
    },
    defaultVariants: {
      variant: 'primary',
      size: 'default',
    },
  }
)

interface Props {
  variant?: NonNullable<Parameters<typeof buttonVariants>[0]>['variant']
  size?: NonNullable<Parameters<typeof buttonVariants>[0]>['size']
  class?: string
}

const props = defineProps<Props>()
</script>

<template>
  <button :class="cn(buttonVariants({ variant, size }), props.class)">
    <slot />
  </button>
</template>
