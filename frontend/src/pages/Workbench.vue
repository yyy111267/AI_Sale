<script setup lang="ts">
import { ref } from 'vue';
import WorkflowBar from '@/components/workbench/WorkflowBar.vue';
import ChatArea from '@/components/workbench/ChatArea.vue';
import InputArea from '@/components/workbench/InputArea.vue';
import RealtimeAssistWindow from '@/components/workbench/RealtimeAssistWindow.vue';
import ConfirmationModal from '@/components/workbench/ConfirmationModal.vue';
import { conversationHistory } from '@/mocks/data';

// State management
const currentAgentId = ref('data');
const messages = ref([...conversationHistory]);

// State for RealtimeAssistWindow
const showAssistWindow = ref(false);

// State for ConfirmationModal
const showConfirmModal = ref(false);
const confirmModalType = ref<'lead-review' | 'high-score-review' | 'minutes-confirm' | 'discount-approval'>('lead-review');
const confirmModalData = ref({});

// Methods
const handleAgentChange = (id: string) => {
  currentAgentId.value = id;
  // Add a system message indicating agent switch
  messages.value.push({
    id: `sys-${Date.now()}`,
    type: 'agent',
    agent: id as any,
    content: `已切换到 ${id === 'data' ? 'Data Agent' : id === 'sdr' ? 'SDR Agent' : 'Sales Agent'}。`,
    contentType: 'text',
    timestamp: '刚刚'
  });
};

const handleSend = (text: string) => {
  // 1. Add user message
  messages.value.push({
    id: `msg-${Date.now()}`,
    type: 'user',
    content: text,
    timestamp: '刚刚'
  });

  // 2. Mock AI thinking & response
  setTimeout(() => {
    messages.value.push({
      id: `msg-${Date.now()}-typing`,
      type: 'agent',
      agent: currentAgentId.value as any,
      content: '正在思考...',
      contentType: 'typing',
      timestamp: '刚刚'
    });

    // Remove typing indicator and add real response after delay
    setTimeout(() => {
      messages.value.pop(); // Remove typing
      
      // Simple mock response logic based on input
      let responseContent = `收到指令："${text}"。\n正在执行${currentAgentId.value}相关任务...`;
      let contentType = 'text';
      let structuredContent = null;

      if (text.includes('挖掘')) {
        contentType = 'structured';
        structuredContent = {
          summary: '为您挖掘到 3 家匹配企业',
          leads: [
            { id: 101, name: '上海未来科技', scale: '500-1000人', revenue: '5亿', signals: ['招聘扩张', '中标公示'], score: 92, confidence: 95 },
            { id: 102, name: '杭州创新动力', scale: '100-500人', revenue: '2亿', signals: ['融资A轮'], score: 85, confidence: 88 },
            { id: 103, name: '苏州智能制造', scale: '1000+人', revenue: '20亿', signals: ['新厂房建设'], score: 88, confidence: 90 },
          ]
        };
      }

      messages.value.push({
        id: `msg-${Date.now()}-ai`,
        type: 'agent',
        agent: currentAgentId.value as any,
        content: structuredContent || responseContent,
        contentType: contentType as any,
        timestamp: '刚刚'
      });
    }, 1500);
  }, 500);
};

defineEmits(['toggle-right-panel']);

// Debug actions
const toggleAssistWindow = () => {
  showAssistWindow.value = !showAssistWindow.value;
};

const openConfirmModal = (type: 'lead-review' | 'high-score-review' | 'minutes-confirm' | 'discount-approval') => {
  confirmModalType.value = type;
  showConfirmModal.value = true;
  // Mock data can be passed here based on type
  confirmModalData.value = {}; 
};

const handleConfirm = (data: any) => {
  console.log('Confirmed:', data);
  showConfirmModal.value = false;
  alert('操作已确认！');
};

const handleReject = () => {
  console.log('Rejected');
  showConfirmModal.value = false;
};
</script>

<template>
  <div class="flex flex-col h-full bg-transparent relative gap-6">
    <!-- Workflow Bar as a Card -->
    <div class="bg-white rounded-xl shadow-sm border border-stone-200/60 p-1">
       <WorkflowBar 
         :active-agent-id="currentAgentId" 
         @change="handleAgentChange"
       />
    </div>
    
    <!-- Chat Area as main focus with transparency -->
    <div class="flex-1 min-h-0 bg-white/80 backdrop-blur-sm rounded-2xl shadow-sm border border-white/50 overflow-hidden relative">
      <ChatArea :messages="messages" />
    </div>
    
    <!-- Input Area floating at bottom -->
    <div class="bg-white rounded-2xl shadow-lg shadow-stone-200/50 border border-stone-100 p-2">
       <InputArea @send="handleSend" />
    </div>
    
    <!-- Debug Buttons Area -->
    <div class="absolute top-24 right-6 z-10 flex flex-col gap-3 opacity-0 hover:opacity-100 transition-opacity duration-300">
      <button 
        class="px-3 py-1 bg-green-500 text-white text-xs rounded shadow hover:bg-green-600 transition"
        @click="toggleAssistWindow"
      >
        {{ showAssistWindow ? '关闭实时辅助' : '开启实时辅助' }}
      </button>
      
      <div class="flex flex-col gap-1 bg-white p-2 rounded shadow border border-gray-200">
        <span class="text-xs font-bold text-gray-500 mb-1">测试弹窗:</span>
        <button 
          class="px-2 py-1 bg-blue-50 text-blue-600 text-xs rounded hover:bg-blue-100 transition text-left"
          @click="openConfirmModal('lead-review')"
        >
          线索审核
        </button>
        <button 
          class="px-2 py-1 bg-blue-50 text-blue-600 text-xs rounded hover:bg-blue-100 transition text-left"
          @click="openConfirmModal('high-score-review')"
        >
          高分复核
        </button>
        <button 
          class="px-2 py-1 bg-blue-50 text-blue-600 text-xs rounded hover:bg-blue-100 transition text-left"
          @click="openConfirmModal('minutes-confirm')"
        >
          纪要确认
        </button>
        <button 
          class="px-2 py-1 bg-blue-50 text-blue-600 text-xs rounded hover:bg-blue-100 transition text-left"
          @click="openConfirmModal('discount-approval')"
        >
          折扣审批
        </button>
      </div>
    </div>
    
    <!-- Components -->
    <RealtimeAssistWindow 
      :visible="showAssistWindow" 
      @close="showAssistWindow = false"
    />

    <ConfirmationModal 
      :visible="showConfirmModal"
      :type="confirmModalType"
      :data="confirmModalData"
      @close="showConfirmModal = false"
      @confirm="handleConfirm"
      @reject="handleReject"
    />
  </div>
</template>
