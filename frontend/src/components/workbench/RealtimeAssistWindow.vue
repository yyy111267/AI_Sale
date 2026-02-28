<script setup lang="ts">
import { ref, onMounted, onUnmounted, reactive, nextTick } from 'vue';
import { 
  Mic, 
  Minus, 
  X, 
  Pause, 
  Square, 
  FileText, 
  Lightbulb, 
  MessageSquare, 
  Activity, 
  Save, 
  Copy, 
  Shield, 
  DollarSign, 
  ArrowRight 
} from 'lucide-vue-next';

// Props
defineProps<{
  visible?: boolean;
}>();

// Emits
const emit = defineEmits<{
  (e: 'close'): void;
  (e: 'minimize'): void;
}>();

// State
const isExpanded = ref(true);
const isRecording = ref(false);
const isPaused = ref(false);
const activeTab = ref('transcript');
const recordingDuration = ref('00:00');
const windowRef = ref<HTMLElement | null>(null);
const headerRef = ref<HTMLElement | null>(null);

// Dragging logic
const drag = reactive({
  isDragging: false,
  x: 0,
  y: 0,
  initialX: 0,
  initialY: 0,
  currentX: 0,
  currentY: 0,
});

const handleMouseDown = (e: MouseEvent) => {
  if (!headerRef.value || !windowRef.value) return;
  
  drag.initialX = e.clientX - drag.x;
  drag.initialY = e.clientY - drag.y;
  drag.isDragging = true;
  
  if (windowRef.value) {
    windowRef.value.classList.add('dragging');
  }
};

const handleMouseMove = (e: MouseEvent) => {
  if (!drag.isDragging) return;
  
  e.preventDefault();
  drag.currentX = e.clientX - drag.initialX;
  drag.currentY = e.clientY - drag.initialY;
  
  drag.x = drag.currentX;
  drag.y = drag.currentY;
  
  if (windowRef.value) {
    windowRef.value.style.transform = `translate(${drag.currentX}px, ${drag.currentY}px)`;
  }
};

const handleMouseUp = () => {
  drag.isDragging = false;
  if (windowRef.value) {
    windowRef.value.classList.remove('dragging');
  }
};

onMounted(() => {
  document.addEventListener('mousemove', handleMouseMove);
  document.addEventListener('mouseup', handleMouseUp);
});

onUnmounted(() => {
  document.removeEventListener('mousemove', handleMouseMove);
  document.removeEventListener('mouseup', handleMouseUp);
});

// Mock Data
const transcript = ref([
  { id: 1, speaker: 'customer', text: '我们目前用的是竞品A，但觉得定制化不够...', time: '05:15' },
  { id: 2, speaker: 'sales', text: '理解您的顾虑，我们的优势就在于...', time: '05:28' },
]);

const insights = ref([
  { id: 1, type: 'budget', label: '预算信号', value: '提及"50-80w/年"', source: '05:15转录', confidence: 95 },
  { id: 2, type: 'decision-maker', label: '决策人', value: '教学总监李老师（已确认）', source: '02:30转录', confidence: 98 },
  { id: 3, type: 'competitor', label: '竞品', value: '正在使用竞品A，合同3个月后到期', source: '05:15转录', confidence: 92 },
  { id: 4, type: 'objection', label: '异议点', value: '担心价格高、实施周期长', source: '04:50转录', confidence: 85 },
]);

const scripts = ref([
  { 
    id: 1, 
    type: 'comparison', 
    title: '竞品对比', 
    trigger: '针对"定制化不够"异议', 
    content: '"理解您的顾虑，竞品A的优势是价格低，但我们的定制化能力和技术支持响应速度是行业领先的，可以为您节省30%的实施时间..."',
    adoptionRate: '78%',
    winRate: '68%'
  },
  { 
    id: 2, 
    type: 'price', 
    title: '价格异议', 
    trigger: '针对"预算紧张"异议', 
    content: '"理解您的预算考虑，我们可以提供分期付款方案（首付40%，剩余按季度支付），同时签2年合同可享受9折优惠..."',
    adoptionRate: '82%',
    winRate: '71%'
  },
]);

// Actions
const toggleRecording = () => {
  if (isRecording.value) {
    isPaused.value = !isPaused.value;
  } else {
    isRecording.value = true;
    isPaused.value = false;
    // Start timer simulation
    startTimer();
  }
};

const stopRecording = () => {
  isRecording.value = false;
  isPaused.value = false;
  recordingDuration.value = '00:00';
  // Stop timer logic
};

const startTimer = () => {
  // Simple mock timer
  let seconds = 0;
  const interval = setInterval(() => {
    if (!isRecording.value || isPaused.value) {
      clearInterval(interval);
      return;
    }
    seconds++;
    const min = Math.floor(seconds / 60).toString().padStart(2, '0');
    const sec = (seconds % 60).toString().padStart(2, '0');
    recordingDuration.value = `${min}:${sec}`;
  }, 1000);
};

const copyScript = (id: number) => {
  // Mock copy
  console.log('Copied script', id);
};

const minimize = () => {
  isExpanded.value = false;
  emit('minimize');
};

const expand = () => {
  isExpanded.value = true;
};

const close = () => {
  emit('close');
};
</script>

<template>
  <!-- Expanded State -->
  <div 
    v-if="visible && isExpanded" 
    ref="windowRef"
    class="realtime-assist-window expanded"
  >
    <!-- Header -->
    <div 
      ref="headerRef" 
      class="window-header"
      @mousedown="handleMouseDown"
    >
      <div class="header-left">
        <Mic class="w-5 h-5" />
        <span class="header-title">实时对话辅助</span>
      </div>
      <div class="header-actions">
        <button class="header-btn" title="最小化" @click="minimize">
          <Minus class="w-4 h-4" />
        </button>
        <button class="header-btn" title="关闭" @click="close">
          <X class="w-4 h-4" />
        </button>
      </div>
    </div>
    
    <!-- Recording Controls -->
    <div class="recording-controls">
      <div class="recording-status">
        <span class="status-indicator" :class="{ 'recording': isRecording && !isPaused }"></span>
        <span class="status-text">{{ isRecording ? (isPaused ? '已暂停' : '录音中...') : '准备就绪' }}</span>
        <span class="duration">{{ recordingDuration }}</span>
      </div>
      <div class="control-buttons">
        <button class="control-btn" @click="toggleRecording">
          <Pause v-if="isRecording && !isPaused" class="w-4 h-4" />
          <Mic v-else class="w-4 h-4" />
          {{ isRecording ? (isPaused ? '继续' : '暂停') : '开始' }}
        </button>
        <button class="control-btn stop" @click="stopRecording" :disabled="!isRecording">
          <Square class="w-4 h-4" />
          停止
        </button>
      </div>
    </div>
    
    <!-- Tabs -->
    <div class="window-tabs">
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'transcript' }"
        @click="activeTab = 'transcript'"
      >
        <FileText class="w-4 h-4" />
        <span>实时转录</span>
      </button>
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'insights' }"
        @click="activeTab = 'insights'"
      >
        <Lightbulb class="w-4 h-4" />
        <span>关键信息</span>
      </button>
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'scripts' }"
        @click="activeTab = 'scripts'"
      >
        <MessageSquare class="w-4 h-4" />
        <span>推荐话术</span>
      </button>
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'sentiment' }"
        @click="activeTab = 'sentiment'"
      >
        <Activity class="w-4 h-4" />
        <span>情绪监测</span>
      </button>
    </div>
    
    <!-- Content -->
    <div class="window-content">
      <!-- Tab 1: Transcript -->
      <div v-show="activeTab === 'transcript'" class="tab-panel active">
        <div class="transcript-container">
          <div 
            v-for="msg in transcript" 
            :key="msg.id" 
            class="transcript-message"
            :class="msg.speaker"
          >
            <div class="speaker-label">{{ msg.speaker === 'customer' ? '客户' : '销售' }}</div>
            <div class="transcript-text">{{ msg.text }}</div>
            <div class="transcript-time">{{ msg.time }}</div>
          </div>
        </div>
      </div>
      
      <!-- Tab 2: Insights -->
      <div v-show="activeTab === 'insights'" class="tab-panel">
        <div class="insights-container">
          <div 
            v-for="insight in insights" 
            :key="insight.id" 
            class="insight-card"
            :class="insight.type"
          >
            <div class="insight-icon">
              <DollarSign v-if="insight.type === 'budget'" class="w-5 h-5" />
              <Shield v-else-if="insight.type === 'competitor'" class="w-5 h-5" />
              <div v-else class="text-xl">{{ insight.type === 'decision-maker' ? '🏢' : '⚠️' }}</div>
            </div>
            <div class="insight-content">
              <div class="insight-label">{{ insight.label }}</div>
              <div class="insight-value">{{ insight.value }}</div>
              <div class="insight-source">来源: {{ insight.source }}</div>
            </div>
            <div class="insight-confidence" :class="insight.confidence > 90 ? 'high' : 'medium'">
              {{ insight.confidence }}%
            </div>
          </div>
        </div>
      </div>
      
      <!-- Tab 3: Scripts -->
      <div v-show="activeTab === 'scripts'" class="tab-panel">
        <div class="scripts-container">
          <div v-for="script in scripts" :key="script.id" class="script-card">
            <div class="script-header">
              <div class="script-type">
                <Shield v-if="script.type === 'comparison'" class="w-4 h-4" />
                <DollarSign v-else class="w-4 h-4" />
                <span>{{ script.title }}</span>
              </div>
              <div class="script-trigger">{{ script.trigger }}</div>
            </div>
            <div class="script-content-text">
              {{ script.content }}
            </div>
            <div class="script-footer">
              <div class="script-meta">
                <span class="adoption-rate">采纳率: {{ script.adoptionRate }}</span>
                <span class="divider">|</span>
                <span class="win-rate">使用后赢单率: {{ script.winRate }}</span>
              </div>
              <button class="copy-btn" @click="copyScript(script.id)">
                <Copy class="w-4 h-4" />
                一键复制
              </button>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Tab 4: Sentiment -->
      <div v-show="activeTab === 'sentiment'" class="tab-panel">
        <div class="sentiment-container">
          <div class="sentiment-card">
            <div class="sentiment-label">😊 客户情绪</div>
            <div class="sentiment-value">中性偏积极</div>
            <div class="sentiment-chart-placeholder h-24 bg-gray-50 rounded flex items-center justify-center text-gray-400 text-xs">
              情绪时序图占位符
            </div>
          </div>
          
          <div class="sentiment-card">
            <div class="sentiment-label">🎯 意向度变化</div>
            <div class="sentiment-trend">
              <span class="score-before">70分</span>
              <ArrowRight class="w-5 h-5 text-gray-400" />
              <span class="score-after declining">68分 ⚠️</span>
            </div>
            <div class="sentiment-reason">
              <strong>轻微下降原因:</strong>
              <ul class="list-disc pl-5 text-xs text-gray-500">
                <li>多次提及"预算紧张"（3次）</li>
                <li>语速变慢（从150词/分 → 120词/分）</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Footer -->
    <div class="window-footer">
      <button class="footer-btn secondary">
        <Save class="w-4 h-4" />
        保存关键信息
      </button>
      <button class="footer-btn primary">
        <FileText class="w-4 h-4" />
        生成会议纪要
      </button>
    </div>
  </div>

  <!-- Minimized State -->
  <div 
    v-else-if="visible" 
    class="realtime-assist-fab"
    @click="expand"
  >
    <div class="fab-icon">
      <Mic class="w-8 h-8 text-white" />
    </div>
    <div class="fab-label">实时辅助</div>
    <div class="fab-pulse"></div>
  </div>
</template>

<style scoped>
/* Window Container */
.realtime-assist-window {
  position: fixed;
  bottom: 24px;
  right: 24px;
  width: 420px;
  height: 600px;
  background: #ffffff;
  border-radius: 16px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.16);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  z-index: 1001;
  transition: opacity 0.4s cubic-bezier(0.68, -0.55, 0.265, 1.55);
}

.realtime-assist-window.dragging {
  transition: none;
  cursor: grabbing;
  opacity: 0.95;
}

/* Header */
.window-header {
  height: 56px;
  background: linear-gradient(135deg, #10b981, #34d399);
  color: white;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  flex-shrink: 0;
  cursor: grab;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-title {
  font-size: 1rem;
  font-weight: 600;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.header-btn {
  width: 32px;
  height: 32px;
  border-radius: 6px;
  border: none;
  background: rgba(255, 255, 255, 0.2);
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.header-btn:hover {
  background: rgba(255, 255, 255, 0.3);
}

/* Recording Controls */
.recording-controls {
  background: #f9fafb;
  border-bottom: 1px solid #e5e7eb;
  padding: 12px 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-shrink: 0;
}

.recording-status {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-indicator {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #ef4444;
  opacity: 0.3;
}

.status-indicator.recording {
  opacity: 1;
  animation: blink 1.5s infinite;
}

@keyframes blink {
  0%, 50%, 100% { opacity: 1; }
  25%, 75% { opacity: 0.3; }
}

.status-text {
  font-size: 0.85rem;
  font-weight: 500;
  color: #1f2329;
}

.duration {
  font-size: 0.85rem;
  font-weight: 600;
  color: #3370ff;
  font-family: 'Monaco', 'Menlo', monospace;
}

.control-buttons {
  display: flex;
  gap: 8px;
}

.control-btn {
  padding: 6px 12px;
  border-radius: 6px;
  border: 1px solid #e5e7eb;
  background: white;
  color: #646a73;
  font-size: 0.8rem;
  font-weight: 500;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 0.2s ease;
}

.control-btn:hover {
  border-color: #3370ff;
  color: #3370ff;
}

.control-btn.stop {
  background: #fee2e2;
  color: #ef4444;
  border-color: #fecaca;
}

.control-btn.stop:hover {
  background: #fecaca;
  border-color: #ef4444;
}

.control-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Tabs */
.window-tabs {
  background: white;
  border-bottom: 1px solid #e5e7eb;
  display: flex;
  padding: 0 12px;
  flex-shrink: 0;
}

.tab-btn {
  flex: 1;
  padding: 12px 8px;
  border: none;
  background: transparent;
  color: #9ca3af;
  font-size: 0.8rem;
  font-weight: 500;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  border-bottom: 2px solid transparent;
  transition: all 0.2s ease;
}

.tab-btn:hover {
  color: #646a73;
}

.tab-btn.active {
  color: #3370ff;
  border-bottom-color: #3370ff;
}

/* Content */
.window-content {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  background: #f9fafb;
}

.tab-panel {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* Transcript */
.transcript-container {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.transcript-message {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 12px;
  border-radius: 8px;
  border-left: 3px solid transparent;
}

.transcript-message.customer {
  background: #eff6ff;
  border-left-color: #3b82f6;
}

.transcript-message.sales {
  background: #f0fdf4;
  border-left-color: #10b981;
}

.speaker-label {
  font-size: 0.75rem;
  font-weight: 600;
  color: #646a73;
  text-transform: uppercase;
}

.transcript-text {
  font-size: 0.9rem;
  line-height: 1.5;
  color: #1f2329;
}

.transcript-time {
  font-size: 0.7rem;
  color: #9ca3af;
  font-family: 'Monaco', 'Menlo', monospace;
}

/* Insights */
.insights-container {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.insight-card {
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 12px;
  display: flex;
  gap: 12px;
  transition: all 0.2s ease;
}

.insight-card:hover {
  border-color: #3370ff;
  box-shadow: 0 2px 8px rgba(51, 112, 255, 0.1);
}

.insight-icon {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  background: #f9fafb;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.insight-card.budget .insight-icon { background: #fef3c7; }
.insight-card.decision-maker .insight-icon { background: #dbeafe; }
.insight-card.competitor .insight-icon { background: #fee2e2; }
.insight-card.objection .insight-icon { background: #fffbeb; }

.insight-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.insight-label {
  font-size: 0.75rem;
  font-weight: 600;
  color: #9ca3af;
  text-transform: uppercase;
}

.insight-value {
  font-size: 0.9rem;
  font-weight: 500;
  color: #1f2329;
  line-height: 1.4;
}

.insight-source {
  font-size: 0.7rem;
  color: #9ca3af;
  font-style: italic;
}

.insight-confidence {
  align-self: flex-start;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
}

.insight-confidence.high {
  background: #d1fae5;
  color: #10b981;
}

.insight-confidence.medium {
  background: #fef3c7;
  color: #f59e0b;
}

/* Scripts */
.scripts-container {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.script-card {
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  overflow: hidden;
  transition: all 0.2s ease;
}

.script-card:hover {
  border-color: #3370ff;
  box-shadow: 0 2px 8px rgba(51, 112, 255, 0.1);
}

.script-header {
  background: #f9fafb;
  padding: 10px 12px;
  border-bottom: 1px solid #e5e7eb;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.script-type {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.85rem;
  font-weight: 600;
  color: #1f2329;
}

.script-type svg {
  color: #3370ff;
}

.script-trigger {
  font-size: 0.75rem;
  color: #646a73;
  background: #e5e7eb;
  padding: 3px 8px;
  border-radius: 4px;
}

.script-content-text {
  padding: 12px;
  font-size: 0.9rem;
  line-height: 1.6;
  color: #1f2329;
  background: #fffef7;
  border-left: 3px solid #fbbf24;
}

.script-footer {
  padding: 10px 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-top: 1px solid #f3f4f6;
}

.script-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.75rem;
  color: #646a73;
}

.adoption-rate { color: #10b981; font-weight: 500; }
.win-rate { color: #3370ff; font-weight: 500; }

.copy-btn {
  padding: 6px 12px;
  border-radius: 6px;
  border: 1px solid #e5e7eb;
  background: white;
  color: #646a73;
  font-size: 0.8rem;
  font-weight: 500;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 0.2s ease;
}

.copy-btn:hover {
  background: #3370ff;
  color: white;
  border-color: #3370ff;
}

/* Sentiment */
.sentiment-container {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.sentiment-card {
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 16px;
}

.sentiment-label {
  font-size: 0.9rem;
  font-weight: 600;
  color: #1f2329;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.sentiment-value {
  font-size: 1.2rem;
  font-weight: 700;
  color: #10b981;
  margin-bottom: 12px;
}

.sentiment-trend {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.score-before, .score-after {
  font-size: 1.5rem;
  font-weight: 700;
}

.score-before { color: #9ca3af; }
.score-after { color: #10b981; }
.score-after.declining { color: #f59e0b; }

.sentiment-reason {
  font-size: 0.85rem;
  color: #646a73;
  line-height: 1.6;
}

/* Footer */
.window-footer {
  height: 60px;
  background: white;
  border-top: 1px solid #e5e7eb;
  padding: 12px 20px;
  display: flex;
  gap: 12px;
  flex-shrink: 0;
}

.footer-btn {
  flex: 1;
  padding: 10px 16px;
  border-radius: 8px;
  font-size: 0.85rem;
  font-weight: 500;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  transition: all 0.2s ease;
}

.footer-btn.primary {
  background: linear-gradient(135deg, #3370ff, #6366f1);
  color: white;
  border: none;
}

.footer-btn.primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(51, 112, 255, 0.3);
}

.footer-btn.secondary {
  background: white;
  color: #646a73;
  border: 1px solid #e5e7eb;
}

.footer-btn.secondary:hover {
  border-color: #3370ff;
  color: #3370ff;
}

/* FAB */
.realtime-assist-fab {
  position: fixed;
  bottom: 24px;
  right: 24px;
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, #10b981, #34d399);
  box-shadow: 0 4px 16px rgba(16, 185, 129, 0.4);
  cursor: pointer;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4px;
  transition: all 0.3s cubic-bezier(0.68, -0.55, 0.265, 1.55);
  z-index: 1000;
}

.realtime-assist-fab:hover {
  transform: scale(1.1);
  box-shadow: 0 6px 24px rgba(16, 185, 129, 0.5);
}

.fab-label {
  font-size: 0.7rem;
  color: white;
  font-weight: 600;
}

.fab-pulse {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  border-radius: 50%;
  background: rgba(16, 185, 129, 0.3);
  animation: pulse-ring 2s infinite;
  pointer-events: none;
}

@keyframes pulse-ring {
  0% { transform: scale(1); opacity: 1; }
  100% { transform: scale(1.5); opacity: 0; }
}
</style>
