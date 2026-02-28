<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue';
import { List, Bot } from 'lucide-vue-next';
import Header from '@/components/layout/Header.vue';
import Sidebar from '@/components/layout/Sidebar.vue';
import RightPanel from '@/components/layout/RightPanel.vue';

const sidebarCollapsed = ref(false);
const mobileMenuOpen = ref(false);
const rightPanelOpen = ref(true);
const activeAgentId = ref('sdr');

// Responsive check
const checkResponsive = () => {
  if (window.innerWidth < 1280) {
    rightPanelOpen.value = false;
  } else {
    rightPanelOpen.value = true;
  }
  
  if (window.innerWidth < 768) {
    sidebarCollapsed.value = false; // Drawer mode on mobile
  }
};

onMounted(() => {
  checkResponsive();
  window.addEventListener('resize', checkResponsive);
});

onUnmounted(() => {
  window.removeEventListener('resize', checkResponsive);
});

const toggleSidebar = () => {
  sidebarCollapsed.value = !sidebarCollapsed.value;
};

const toggleMobileMenu = () => {
  mobileMenuOpen.value = !mobileMenuOpen.value;
};

const closeMobileMenu = () => {
  mobileMenuOpen.value = false;
};

const toggleRightPanel = () => {
  rightPanelOpen.value = !rightPanelOpen.value;
};

const handleAgentSelect = (id: string) => {
  activeAgentId.value = id;
  // On mobile, close sidebar after selection
  if (window.innerWidth < 768) {
    mobileMenuOpen.value = false;
  }
  // Ensure right panel shows relevant data
  if (window.innerWidth >= 1280) {
    rightPanelOpen.value = true;
  }
};
</script>

<template>
  <div class="min-h-screen bg-white flex flex-col">
    <Header @toggle-mobile-menu="toggleMobileMenu" />
    
    <div class="flex flex-1 pt-[60px] h-screen overflow-hidden">
      <Sidebar 
        :collapsed="sidebarCollapsed" 
        :mobile-open="mobileMenuOpen"
        @toggle-collapse="toggleSidebar"
        @close-mobile="closeMobileMenu"
        @select-agent="handleAgentSelect"
      />
      
      <main 
        class="flex-1 flex flex-col min-w-0 transition-all duration-300 relative bg-body"
        :class="[
          sidebarCollapsed ? 'md:ml-[68px]' : 'md:ml-[240px]',
          rightPanelOpen ? 'xl:mr-[360px]' : ''
        ]"
      >
        <div class="flex-1 flex flex-col h-full p-4 md:p-6 lg:p-8 overflow-hidden max-w-[1600px] mx-auto w-full">
           <router-view 
            :active-agent-id="activeAgentId"
            @toggle-right-panel="toggleRightPanel"
          />
        </div>
      </main>
      
      <RightPanel 
        :agent-id="activeAgentId"
        :is-open="rightPanelOpen"
        @close="rightPanelOpen = false"
      />

      <!-- AI Copilot Floating Button -->
      <button 
        class="fixed right-6 bottom-6 w-14 h-14 bg-stone-900 text-white rounded-full shadow-2xl shadow-stone-900/40 flex items-center justify-center z-50 hover:scale-110 hover:-translate-y-1 transition-all duration-300 border border-stone-700 group"
        title="AI Copilot"
      >
        <div class="absolute inset-0 bg-gradient-to-tr from-brand-primary to-purple-600 rounded-full opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
        <Bot class="w-7 h-7 relative z-10" />
      </button>

      <!-- Tablet/Mobile Right Panel Toggle (if collapsed) -->
      <button 
        v-if="!rightPanelOpen"
        class="fixed right-6 bottom-24 w-12 h-12 bg-white text-stone-600 rounded-full shadow-lg border border-stone-200 flex items-center justify-center z-40 xl:hidden hover:scale-105 transition-transform"
        @click="rightPanelOpen = true"
      >
        <List class="w-6 h-6" />
      </button>
    </div>
  </div>
</template>
