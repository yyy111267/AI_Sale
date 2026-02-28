<script setup lang="ts">
import { ref, nextTick } from 'vue';
import { 
  Paperclip, 
  Mic, 
  Zap, 
  Send, 
  ChevronDown 
} from 'lucide-vue-next';

const inputValue = ref('');
const isFocused = ref(false);
const textareaRef = ref<HTMLTextAreaElement | null>(null);

const quickPrompts = [
  '线索挖掘：行业规模【】您希望的企业类型是【】、企业规模是【】',
  '线索清洗和评分：请按 ICP 匹配度与活跃度进行评分，输出高/中/低优先级',
  '销售话术生成：客户行业【】、痛点【】、预算区间【】，请生成首轮电话话术'
];

const autoResize = (event: Event) => {
  const textarea = event.target as HTMLTextAreaElement;
  textarea.style.height = 'auto';
  textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
};

const emit = defineEmits(['send']);

const handleSend = () => {
  if (!inputValue.value.trim()) return;
  emit('send', inputValue.value);
  inputValue.value = '';
  if (textareaRef.value) {
    textareaRef.value.style.height = 'auto';
  }
};

const applyPrompt = async (prompt: string) => {
  inputValue.value = prompt;
  await nextTick();
  if (textareaRef.value) {
    textareaRef.value.focus();
    textareaRef.value.style.height = 'auto';
    textareaRef.value.style.height = Math.min(textareaRef.value.scrollHeight, 120) + 'px';
  }
};
</script>

<template>
  <div class="bg-white border-t border-gray-200 p-4 pb-6 z-20">
    <!-- Hints -->
    <div class="hidden md:flex items-center gap-2 px-3 py-2 bg-blue-50 rounded-lg mb-3 text-xs text-blue-600">
      <Zap class="w-3.5 h-3.5 fill-current" />
      <span>提示: 直接选择快捷指令或模板提示词，可更快开始</span>
    </div>

    <!-- Quick Prompts -->
    <div class="hidden md:flex flex-wrap gap-2 mb-3">
      <button
        v-for="prompt in quickPrompts"
        :key="prompt"
        class="px-3 py-1.5 text-xs bg-white border border-gray-200 rounded-full text-gray-600 hover:border-brand-primary hover:text-brand-primary transition"
        @click="applyPrompt(prompt)"
      >
        {{ prompt }}
      </button>
    </div>

    <!-- Input Container -->
    <div 
      class="border rounded-xl transition-all duration-200 bg-white"
      :class="isFocused ? 'border-brand-primary ring-2 ring-brand-primary/10' : 'border-gray-200'"
    >
      <textarea
        ref="textareaRef"
        v-model="inputValue"
        class="w-full max-h-[120px] min-h-[48px] p-3 rounded-t-xl resize-none outline-none text-sm text-gray-900 placeholder-gray-400 bg-transparent"
        placeholder="示例：线索挖掘：行业规模【】您希望的企业类型是【】、企业规模是【】"
        rows="1"
        @input="autoResize"
        @focus="isFocused = true"
        @blur="isFocused = false"
      ></textarea>

      <!-- Toolbar -->
      <div class="flex items-center justify-between px-2 pb-2">
        <div class="flex items-center gap-1">
          <button class="p-2 text-gray-500 hover:bg-gray-100 rounded-lg transition-colors flex items-center gap-2 group">
            <Paperclip class="w-4 h-4" />
            <span class="text-xs hidden group-hover:block">上传</span>
          </button>
          <button class="p-2 text-gray-500 hover:bg-gray-100 rounded-lg transition-colors flex items-center gap-2 group">
            <Mic class="w-4 h-4" />
            <span class="text-xs hidden group-hover:block">语音</span>
          </button>
          <div class="h-4 w-px bg-gray-200 mx-1"></div>
          <button class="p-2 text-gray-500 hover:bg-gray-100 rounded-lg transition-colors flex items-center gap-1 text-xs font-medium">
            <Zap class="w-4 h-4 text-amber-500" />
            <span>快捷指令</span>
            <ChevronDown class="w-3 h-3" />
          </button>
        </div>

        <button 
          class="flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all"
          :class="inputValue.trim() ? 'bg-brand-primary text-white shadow-md shadow-brand-primary/30 hover:scale-105' : 'bg-gray-100 text-gray-400 cursor-not-allowed'"
          :disabled="!inputValue.trim()"
          @click="handleSend"
        >
          <span>发送</span>
          <Send class="w-3.5 h-3.5" />
        </button>
      </div>
    </div>
  </div>
</template>
