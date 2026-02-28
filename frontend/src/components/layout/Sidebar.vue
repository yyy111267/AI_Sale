<script setup lang="ts">
import { computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { 
  ChevronLeft, 
  List, 
  Target, 
  Users, 
  Settings, 
  HelpCircle, 
  Lightbulb,
  LayoutDashboard,
  Briefcase,
  BarChart3
} from 'lucide-vue-next';
import { agents } from '@/mocks/data';

const props = defineProps<{
  collapsed?: boolean;
  mobileOpen?: boolean;
}>();

const emit = defineEmits(['toggle-collapse', 'close-mobile', 'select-agent']);
const router = useRouter();
const route = useRoute();

const activeAgentId = computed(() => {
  return agents.find(a => a.status === 'active')?.id || 'sdr';
});

const handleAgentClick = (id: string) => {
  emit('select-agent', id);
};

const isLeadsActive = computed(() => route.path === '/leads');

const handleLeadsClick = () => {
  router.push('/leads');
  emit('close-mobile');
};
</script>

<template>
  <aside 
    class="sidebar fixed left-0 top-[60px] bottom-0 w-[240px] bg-sidebar border-r border-stone-800 z-40 transition-all duration-300 flex flex-col shadow-xl"
    :class="[
      mobileOpen ? 'translate-x-0' : '-translate-x-full md:translate-x-0',
      collapsed ? 'md:w-[68px]' : 'md:w-[240px]'
    ]"
  >
    <!-- Header -->
    <div class="sidebar-header p-5 flex items-center justify-between">
      <h3 class="font-heading font-semibold text-stone-100 tracking-wide" :class="{ 'hidden': collapsed }">AI CRM</h3>
      <button 
        class="text-stone-500 hover:text-stone-300 hidden md:block transition-colors"
        @click="emit('toggle-collapse')"
      >
        <ChevronLeft class="w-5 h-5 transition-transform" :class="{ 'rotate-180': collapsed }" />
      </button>
    </div>

    <!-- Nav Menu -->
    <div class="flex-1 overflow-y-auto py-2 scrollbar-hide">
      <nav class="space-y-1 px-3">
        <!-- Dashboard -->
        <router-link 
          to="/" 
          class="nav-item flex items-center gap-3 px-3 py-2.5 rounded-lg text-stone-400 hover:bg-sidebar-hover hover:text-stone-100 transition-all duration-200 group"
          active-class="bg-sidebar-hover text-brand-primary font-medium"
        >
          <LayoutDashboard class="w-5 h-5 group-hover:scale-110 transition-transform duration-200" />
          <span v-if="!collapsed" class="text-sm">工作台</span>
        </router-link>

        <div class="my-3 border-t border-stone-800 mx-2 opacity-50"></div>

        <!-- Business Menu -->
        <div v-if="!collapsed" class="px-3 pt-2 pb-2">
          <span class="text-[10px] font-bold text-stone-500 uppercase tracking-widest">业务流程</span>
        </div>

        <!-- Lead Mining (Data Agent) -->
        <a href="#" 
           class="nav-item flex items-center gap-3 px-3 py-2.5 rounded-lg text-stone-400 hover:bg-sidebar-hover hover:text-stone-100 transition-all duration-200 group"
           @click.prevent="handleAgentClick('data')"
        >
           <Lightbulb class="w-5 h-5 group-hover:scale-110 transition-transform duration-200" :class="{'text-agent-data': activeAgentId === 'data'}" />
           <span v-if="!collapsed" class="text-sm">线索挖掘</span>
        </a>

        <!-- Leads (SDR Agent) -->
        <router-link 
           to="/leads"
           class="nav-item flex items-center gap-3 px-3 py-2.5 rounded-lg text-stone-400 hover:bg-sidebar-hover hover:text-stone-100 transition-all duration-200 group"
           active-class="bg-sidebar-hover text-brand-primary font-medium"
           @click="emit('close-mobile')"
        >
           <List class="w-5 h-5 group-hover:scale-110 transition-transform duration-200" />
           <span v-if="!collapsed" class="text-sm">线索管理</span>
        </router-link>

        <!-- Opportunities (Sales Agent) -->
        <router-link 
           to="/opportunities" 
           class="nav-item flex items-center gap-3 px-3 py-2.5 rounded-lg text-stone-400 hover:bg-sidebar-hover hover:text-stone-100 transition-all duration-200 group"
           active-class="bg-sidebar-hover text-brand-primary font-medium"
           @click="emit('close-mobile')"
        >
           <Target class="w-5 h-5 group-hover:scale-110 transition-transform duration-200" />
           <span v-if="!collapsed" class="text-sm">商机推进</span>
        </router-link>

        <div class="my-3 border-t border-stone-800 mx-2 opacity-50"></div>

        <!-- Analytics -->
        <router-link 
          to="/dashboard" 
          class="nav-item flex items-center gap-3 px-3 py-2.5 rounded-lg text-stone-400 hover:bg-sidebar-hover hover:text-stone-100 transition-all duration-200 group"
          active-class="bg-sidebar-hover text-brand-primary font-medium"
        >
          <BarChart3 class="w-5 h-5 group-hover:scale-110 transition-transform duration-200" />
          <span v-if="!collapsed" class="text-sm">数据仪表盘</span>
        </router-link>
      </nav>
    </div>

    <!-- Footer -->
    <div class="p-4 border-t border-stone-800 space-y-1 bg-stone-900/50 backdrop-blur-sm">
      <a href="#" class="nav-item flex items-center gap-3 px-3 py-2.5 rounded-lg text-stone-400 hover:bg-sidebar-hover hover:text-stone-100 transition-all duration-200 group">
        <Settings class="w-5 h-5 group-hover:rotate-90 transition-transform duration-500" />
        <span v-if="!collapsed" class="text-sm">设置</span>
      </a>
      <a href="#" class="nav-item flex items-center gap-3 px-3 py-2.5 rounded-lg text-stone-400 hover:bg-sidebar-hover hover:text-stone-100 transition-all duration-200 group">
        <HelpCircle class="w-5 h-5 group-hover:scale-110 transition-transform duration-200" />
        <span v-if="!collapsed" class="text-sm">使用指南</span>
      </a>
    </div>
  </aside>
  
  <!-- Mobile Overlay -->
  <div 
    v-if="mobileOpen" 
    class="fixed inset-0 bg-stone-900/80 backdrop-blur-sm z-30 md:hidden transition-opacity"
    @click="emit('close-mobile')"
  ></div>
</template>

<style scoped>
/* Custom Scrollbar for Sidebar */
.scrollbar-hide::-webkit-scrollbar {
    display: none;
}
.scrollbar-hide {
    -ms-overflow-style: none;
    scrollbar-width: none;
}
</style>
