<script setup lang="ts">
import { ChevronRight, ChevronDown, Check } from 'lucide-vue-next';

defineProps<{
  activeAgentId: string;
}>();

const emit = defineEmits(['change']);
</script>

<template>
  <div class="h-[44px] bg-white border-b border-gray-200 flex items-center justify-between px-5 shrink-0">
    <!-- Breadcrumbs -->
    <div class="flex items-center gap-3 overflow-x-auto no-scrollbar">
      
      <!-- Stage 1: Data -->
      <div 
        class="flex items-center gap-2 px-3 py-1.5 rounded-lg cursor-pointer transition-colors"
        :class="activeAgentId === 'data' ? 'bg-blue-50 border border-blue-200' : 'hover:bg-gray-50'"
        @click="emit('change', 'data')"
      >
        <div class="w-5 h-5 rounded-full bg-emerald-100 text-emerald-600 flex items-center justify-center text-xs">
          <Check class="w-3 h-3" />
        </div>
        <div>
          <div class="text-xs font-semibold text-gray-900">Data Agent</div>
          <div class="text-[10px] text-gray-500 hidden sm:block">线索挖掘</div>
        </div>
      </div>

      <ChevronRight class="w-4 h-4 text-gray-300 shrink-0" />

      <!-- Stage 2: SDR -->
      <div 
        class="flex items-center gap-2 px-3 py-1.5 rounded-lg cursor-pointer transition-colors"
        :class="activeAgentId === 'sdr' ? 'bg-blue-50 border border-brand-primary' : 'hover:bg-gray-50'"
        @click="emit('change', 'sdr')"
      >
        <div class="w-5 h-5 flex items-center justify-center text-lg animate-pulse">
          ⚡
        </div>
        <div>
          <div class="text-xs font-semibold text-gray-900">SDR Agent</div>
          <div class="text-[10px] text-brand-primary font-medium flex items-center gap-1">
            <span>60%</span>
            <span class="w-10 h-1 bg-gray-200 rounded-full overflow-hidden inline-block align-middle">
              <span class="block h-full bg-brand-primary w-[60%]"></span>
            </span>
          </div>
        </div>
      </div>

      <ChevronRight class="w-4 h-4 text-gray-300 shrink-0" />

      <!-- Stage 3: Sales -->
      <div 
        class="flex items-center gap-2 px-3 py-1.5 rounded-lg cursor-pointer transition-colors"
        :class="activeAgentId === 'sales' ? 'bg-blue-50 border border-blue-200' : 'hover:bg-gray-50'"
        @click="emit('change', 'sales')"
      >
        <div class="w-5 h-5 flex items-center justify-center text-lg grayscale">
          ⏸
        </div>
        <div>
          <div class="text-xs font-semibold text-gray-900">Sales Agent</div>
          <div class="text-[10px] text-gray-500 hidden sm:block">需求挖掘</div>
        </div>
      </div>
    </div>

    <!-- Toggle Details -->
    <button class="flex items-center gap-1 text-xs text-gray-500 hover:text-gray-900 transition-colors">
      <span class="hidden sm:inline">展开详情</span>
      <ChevronDown class="w-3 h-3" />
    </button>
  </div>
</template>
