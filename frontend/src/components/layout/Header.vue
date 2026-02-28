<script setup lang="ts">
import { Search, Bell, HelpCircle, Menu, ChevronDown } from 'lucide-vue-next';
import { currentUser } from '@/mocks/data';

defineEmits(['toggle-mobile-menu']);
</script>

<template>
  <header class="h-[60px] bg-white border-b border-gray-200 fixed top-0 left-0 right-0 z-50 flex items-center justify-between px-4 md:px-6">
    <!-- Left: Logo & Mobile Menu -->
    <div class="flex items-center gap-4">
      <button 
        class="md:hidden p-2 -ml-2 text-gray-600"
        @click="$emit('toggle-mobile-menu')"
      >
        <Menu class="w-6 h-6" />
      </button>
      
      <div class="flex items-center gap-2">
        <div class="w-8 h-8 rounded-lg bg-gradient-to-br from-brand-primary to-indigo-500 flex items-center justify-center text-white font-bold">
          AI
        </div>
        <span class="text-xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-brand-primary to-indigo-500 hidden sm:block">
          AI CRM
        </span>
        <span class="text-gray-500 text-sm font-medium border-l border-gray-300 pl-3 ml-1 hidden md:block">
          智能工作台
        </span>
      </div>
    </div>

    <!-- Center: Search (Desktop) -->
    <div class="hidden md:flex flex-1 max-w-[400px] mx-4">
      <div class="relative w-full group">
        <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
          <Search class="h-4 w-4 text-gray-400 group-focus-within:text-brand-primary transition-colors" />
        </div>
        <input 
          type="text" 
          class="block w-full pl-10 pr-3 py-2 border border-gray-200 rounded-lg leading-5 bg-gray-50 placeholder-gray-400 focus:outline-none focus:bg-white focus:ring-1 focus:ring-brand-primary focus:border-brand-primary sm:text-sm transition-all duration-200" 
          placeholder="搜索线索、对话历史、客户名称..." 
        />
        <div class="absolute inset-y-0 right-0 pr-2 flex items-center pointer-events-none">
          <kbd class="inline-flex items-center border border-gray-200 rounded px-2 text-xs font-sans font-medium text-gray-400">⌘K</kbd>
        </div>
      </div>
    </div>

    <!-- Right: Actions & User -->
    <div class="flex items-center gap-2 md:gap-4">
      <button class="md:hidden p-2 text-gray-500 hover:bg-gray-100 rounded-lg">
        <Search class="w-5 h-5" />
      </button>
      
      <button class="relative p-2 text-gray-500 hover:bg-gray-100 rounded-lg transition-colors">
        <Bell class="w-5 h-5" />
        <span class="absolute top-1.5 right-1.5 w-2 h-2 bg-red-500 rounded-full border border-white"></span>
      </button>
      
      <button class="hidden md:block p-2 text-gray-500 hover:bg-gray-100 rounded-lg transition-colors">
        <HelpCircle class="w-5 h-5" />
      </button>

      <div class="h-6 w-px bg-gray-200 hidden md:block"></div>

      <button class="flex items-center gap-2 hover:bg-gray-50 p-1.5 rounded-lg transition-colors">
        <div class="w-8 h-8 rounded-full bg-gradient-to-br from-brand-primary to-indigo-500 text-white flex items-center justify-center text-sm font-semibold">
          {{ currentUser.avatar }}
        </div>
        <ChevronDown class="w-4 h-4 text-gray-400 hidden md:block" />
      </button>
    </div>
  </header>
</template>
