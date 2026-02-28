<script setup lang="ts">
import { ref, computed } from 'vue';
import { 
  X, 
  AlertCircle, 
  Bell, 
  FileText, 
  DollarSign,
  Building,
  Target,
  Edit,
  ArrowRight,
  Archive,
  Save,
  Check,
  RefreshCw,
  Info,
  Shield,
  Clock
} from 'lucide-vue-next';

// Types
type ModalType = 'lead-review' | 'high-score-review' | 'minutes-confirm' | 'discount-approval';

interface Props {
  visible?: boolean;
  type?: ModalType;
  data?: any;
}

const props = withDefaults(defineProps<Props>(), {
  visible: false,
  type: 'lead-review',
  data: () => ({})
});

const emit = defineEmits<{
  (e: 'close'): void;
  (e: 'confirm', data: any): void;
  (e: 'reject'): void;
  (e: 'supplement', data: any): void;
}>();

// State
const showManualInput = ref(false);
const discountReason = ref('');
const isEditingMinutes = ref(false);

// Computed
const modalTitle = computed(() => {
  switch (props.type) {
    case 'lead-review': return '线索需要审核';
    case 'high-score-review': return '需要主管审批';
    case 'minutes-confirm': return '会议纪要待确认';
    case 'discount-approval': return '折扣审批';
    default: return '需要确认';
  }
});

const modalSubtitle = computed(() => {
  switch (props.type) {
    case 'lead-review': return 'Data Agent 挖掘的线索质量未达标，需要您的审核';
    case 'high-score-review': return '以下线索评分过高（≥90分），需要您的复核';
    case 'minutes-confirm': return 'Sales Agent 已自动生成会议纪要，请确认准确性';
    case 'discount-approval': return '该报价超出标准折扣范围，需要主管审批';
    default: return '';
  }
});

const headerIcon = computed(() => {
  switch (props.type) {
    case 'lead-review': return { icon: AlertCircle, class: 'warning' };
    case 'high-score-review': return { icon: Bell, class: 'info' };
    case 'minutes-confirm': return { icon: FileText, class: 'success' };
    case 'discount-approval': return { icon: DollarSign, class: 'warning' };
    default: return { icon: AlertCircle, class: 'warning' };
  }
});

// Actions
const close = () => emit('close');
const confirm = () => emit('confirm', props.data);
const reject = () => emit('reject');
const toggleManualInput = () => showManualInput.value = !showManualInput.value;
const enableEditMinutes = () => isEditingMinutes.value = true;
</script>

<template>
  <div v-if="visible" class="modal-overlay">
    <div class="modal-dialog" :class="[type]">
      <!-- Header -->
      <div class="modal-header">
        <div class="header-icon" :class="headerIcon.class">
          <component :is="headerIcon.icon" class="w-6 h-6" />
        </div>
        <div class="header-content">
          <h3 class="modal-title">{{ modalTitle }}</h3>
          <p class="modal-subtitle">{{ modalSubtitle }}</p>
        </div>
        <button class="modal-close" @click="close">
          <X class="w-5 h-5" />
        </button>
      </div>
      
      <!-- Body -->
      <div class="modal-body">
        
        <!-- Scene 1: Lead Review -->
        <template v-if="type === 'lead-review'">
          <div class="info-section">
            <h4 class="section-title">📋 线索信息</h4>
            <div class="info-grid">
              <div class="info-row">
                <span class="info-label">公司名称</span>
                <span class="info-value">{{ data.companyName || '上海某教育科技公司' }}</span>
                <span class="status-icon ok"><Check class="w-4 h-4 text-green-500" /></span>
              </div>
              <div class="info-row">
                <span class="info-label">行业</span>
                <span class="info-value">{{ data.industry || '在线教育' }}</span>
                <span class="status-icon ok"><Check class="w-4 h-4 text-green-500" /></span>
              </div>
              <div class="info-row missing">
                <span class="info-label">联系人</span>
                <span class="info-value empty">未找到</span>
                <span class="status-icon error"><X class="w-4 h-4 text-red-500" /></span>
              </div>
            </div>
          </div>
          
          <div class="quality-section">
            <h4 class="section-title">📊 质量评估</h4>
            <div class="quality-metrics">
              <div class="metric-item">
                <div class="metric-label">完整度</div>
                <div class="metric-value-bar">
                  <div class="progress-bar">
                    <div class="progress-fill warning" style="width: 60%;"></div>
                  </div>
                  <span class="metric-value">60%</span>
                </div>
              </div>
            </div>
          </div>
          
          <div class="suggestion-section">
            <div class="suggestion-box warning">
              <AlertCircle class="w-5 h-5" />
              <div class="suggestion-text">
                <strong>提示:</strong> 联系方式缺失，建议补充后再推进到SDR Agent进行评分
              </div>
            </div>
          </div>
          
          <div class="manual-input-section">
            <button class="toggle-input-btn" @click="toggleManualInput">
              <Edit class="w-4 h-4" />
              <span>手工补充信息</span>
            </button>
            
            <div v-if="showManualInput" class="input-fields">
              <div class="form-group">
                <label>联系人姓名</label>
                <input type="text" class="form-input" placeholder="请输入联系人姓名" />
              </div>
              <div class="form-group">
                <label>联系电话</label>
                <input type="tel" class="form-input" placeholder="请输入联系电话" />
              </div>
            </div>
          </div>
        </template>
        
        <!-- Scene 2: High Score Review -->
        <template v-if="type === 'high-score-review'">
          <div class="lead-overview">
            <div class="overview-header">
              <h4 class="lead-name">{{ data.companyName || '上海某K12机构' }}</h4>
              <div class="score-badge high">
                <span class="score-value">92分</span>
                <span class="score-breakdown">(静态: 38 + 动态: 54)</span>
              </div>
            </div>
            <div class="overview-meta">
              <span class="meta-item">
                <Building class="w-4 h-4" />
                120人 | 800w营收
              </span>
              <span class="meta-item">
                <Target class="w-4 h-4" />
                置信度: 95%
              </span>
            </div>
          </div>
          
          <div class="scoring-details">
            <h4 class="section-title">📊 评分依据</h4>
            <div class="score-category">
              <div class="category-header">
                <span class="category-name">静态分 (38/40)</span>
                <span class="category-value">95%</span>
              </div>
              <div class="score-items">
                <div class="score-item">
                  <Check class="item-icon w-4 h-4" />
                  <span class="item-name">行业匹配</span>
                  <span class="item-detail">K12教育</span>
                  <span class="item-score">+10</span>
                </div>
              </div>
            </div>
          </div>
          
          <div class="anomaly-alert">
            <h4 class="section-title alert">⚠️ 异常信号</h4>
            <div class="anomaly-box">
              <div class="anomaly-type">高频访问</div>
              <div class="anomaly-detail">1小时内访问案例页10次</div>
              <div class="anomaly-risk">风险评估: 可能是竞对调研</div>
            </div>
          </div>
        </template>
        
        <!-- Scene 3: Minutes Confirm -->
        <template v-if="type === 'minutes-confirm'">
          <div class="minutes-meta">
            <div class="meta-row">
              <span class="meta-label">会议时间:</span>
              <span class="meta-value">2025-03-10 14:30</span>
            </div>
            <div class="meta-row">
              <span class="meta-label">客户:</span>
              <span class="meta-value">上海某K12机构 - 李总</span>
            </div>
          </div>
          
          <div class="minutes-content">
            <div class="minutes-section">
              <div class="section-header">
                <h4>📋 客户需求</h4>
                <button class="edit-section-btn" @click="enableEditMinutes">
                  <Edit class="w-4 h-4" />
                </button>
              </div>
              <div class="section-content" :class="{ editing: isEditingMinutes }">
                <ul class="needs-list list-decimal pl-5">
                  <li>定制化AI教学助手，支持K12数学、英语学科</li>
                  <li>智能作业批改，准确率要求≥95%</li>
                </ul>
              </div>
            </div>
            
            <div class="minutes-section">
              <div class="section-header">
                <h4>✅ 下一步行动</h4>
              </div>
              <div class="section-content">
                <div class="actions-timeline">
                  <div class="action-item">
                    <div class="action-task">1周内发送定制化方案PPT</div>
                    <div class="action-deadline">截止: 2025-03-17</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </template>
        
        <!-- Scene 4: Discount Approval -->
        <template v-if="type === 'discount-approval'">
          <div class="pricing-info">
            <div class="pricing-row">
              <span class="pricing-label">原价</span>
              <span class="pricing-value original">68w/年</span>
            </div>
            <div class="pricing-row highlight">
              <span class="pricing-label">折扣后</span>
              <span class="pricing-value discounted">60w/年</span>
              <span class="discount-badge">88折</span>
            </div>
            <div class="pricing-row">
              <span class="pricing-label">优惠金额</span>
              <span class="pricing-value savings">-8w</span>
            </div>
          </div>
          
          <div class="approval-policy">
            <h4 class="section-title">📜 审批权限</h4>
            <div class="policy-grid">
              <div class="policy-item active">
                <span class="policy-range">折扣 9-8折</span>
                <span class="policy-approver">销售主管审批</span>
                <span class="policy-status required">需审批</span>
              </div>
            </div>
          </div>
          
          <div class="discount-reason">
            <h4 class="section-title">📝 折扣理由</h4>
            <textarea 
              v-model="discountReason"
              class="reason-input form-textarea" 
              placeholder="请说明给予折扣的理由（必填）"
              rows="3"
            ></textarea>
          </div>
          
          <div class="ai-suggestion">
            <h4 class="section-title">💡 AI建议</h4>
            <div class="suggestion-box info">
              <Info class="w-5 h-5" />
              <div class="suggestion-text">
                建议：可接受60w折扣，但需增加附加条件（如"推荐1个新客户享受额外折扣"），以降低折扣风险。
              </div>
            </div>
          </div>
        </template>
        
      </div>
      
      <!-- Footer -->
      <div class="modal-footer">
        <!-- Lead Review Buttons -->
        <template v-if="type === 'lead-review'">
          <button class="btn-action tertiary" @click="reject">
            <Archive class="w-4 h-4" />
            标记为低质量
          </button>
          <button class="btn-action secondary">
            <Save class="w-4 h-4" />
            保存到线索池
          </button>
          <button class="btn-action primary" @click="confirm">
            <ArrowRight class="w-4 h-4" />
            直接推进到SDR
          </button>
        </template>
        
        <!-- High Score Review Buttons -->
        <template v-if="type === 'high-score-review'">
          <button class="btn-action tertiary" @click="reject">
            <Shield class="w-4 h-4" />
            标记为竞对调研
          </button>
          <button class="btn-action secondary">
            <Edit class="w-4 h-4" />
            调整评分
          </button>
          <button class="btn-action primary" @click="confirm">
            <Check class="w-4 h-4" />
            确认并推进
          </button>
        </template>
        
        <!-- Minutes Confirm Buttons -->
        <template v-if="type === 'minutes-confirm'">
          <button class="btn-action secondary">
            <RefreshCw class="w-4 h-4" />
            重新生成
          </button>
          <button class="btn-action secondary" @click="enableEditMinutes">
            <Edit class="w-4 h-4" />
            手工修改
          </button>
          <button class="btn-action primary" @click="confirm">
            <Check class="w-4 h-4" />
            确认无误
          </button>
        </template>
        
        <!-- Discount Approval Buttons -->
        <template v-if="type === 'discount-approval'">
          <button class="btn-action secondary" @click="reject">
            <X class="w-4 h-4" />
            拒绝申请
          </button>
          <button class="btn-action primary" @click="confirm">
            <Check class="w-4 h-4" />
            批准折扣
          </button>
        </template>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* Modal Overlay */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  animation: fade-in 0.2s ease;
}

@keyframes fade-in {
  from { opacity: 0; }
  to { opacity: 1; }
}

/* Modal Dialog */
.modal-dialog {
  background: white;
  border-radius: 16px;
  box-shadow: 0 16px 64px rgba(0, 0, 0, 0.24);
  max-width: 600px;
  width: 90%;
  max-height: 80vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  animation: scale-fade-in 0.3s cubic-bezier(0.68, -0.55, 0.265, 1.55);
}

@keyframes scale-fade-in {
  0% { opacity: 0; transform: scale(0.9) translateY(20px); }
  100% { opacity: 1; transform: scale(1) translateY(0); }
}

/* Header */
.modal-header {
  padding: 24px;
  border-bottom: 1px solid #e5e7eb;
  display: flex;
  gap: 16px;
  align-items: flex-start;
}

.header-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.header-icon.warning { background: #fef3c7; color: #f59e0b; }
.header-icon.info { background: #dbeafe; color: #3b82f6; }
.header-icon.success { background: #d1fae5; color: #10b981; }
.header-icon.error { background: #fee2e2; color: #ef4444; }

.header-content { flex: 1; }
.modal-title { font-size: 1.2rem; font-weight: 700; color: #1f2329; margin: 0 0 4px 0; }
.modal-subtitle { font-size: 0.9rem; color: #646a73; margin: 0; }

.modal-close {
  width: 32px;
  height: 32px;
  border-radius: 6px;
  border: none;
  background: transparent;
  color: #9ca3af;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.modal-close:hover { background: #f3f4f6; color: #1f2329; }

/* Body */
.modal-body { flex: 1; overflow-y: auto; padding: 24px; }

/* Footer */
.modal-footer {
  padding: 16px 24px;
  border-top: 1px solid #e5e7eb;
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

/* Buttons */
.btn-action {
  padding: 10px 16px;
  border-radius: 8px;
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.2s ease;
}

.btn-action.primary { background: linear-gradient(135deg, #3370ff, #6366f1); color: white; border: none; }
.btn-action.primary:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(51, 112, 255, 0.3); }

.btn-action.secondary { background: white; color: #646a73; border: 1px solid #e5e7eb; }
.btn-action.secondary:hover { border-color: #3370ff; color: #3370ff; }

.btn-action.tertiary { background: #fee2e2; color: #ef4444; border: 1px solid #fecaca; }
.btn-action.tertiary:hover { background: #fecaca; }

/* Info Grid */
.info-grid { display: flex; flex-direction: column; gap: 8px; }
.info-row {
  display: grid;
  grid-template-columns: 100px 1fr 32px;
  align-items: center;
  padding: 10px 12px;
  background: #f9fafb;
  border-radius: 6px;
}
.info-row.missing { background: #fef2f2; border: 1px solid #fecaca; }
.info-label { font-size: 0.85rem; font-weight: 500; color: #646a73; }
.info-value { font-size: 0.9rem; color: #1f2329; }
.info-value.empty { color: #ef4444; font-style: italic; }

/* Metrics */
.quality-metrics { margin-top: 16px; }
.metric-value-bar { display: flex; align-items: center; gap: 12px; }
.progress-bar { flex: 1; height: 8px; background: #e5e7eb; border-radius: 4px; overflow: hidden; }
.progress-fill { height: 100%; border-radius: 4px; }
.progress-fill.warning { background: linear-gradient(90deg, #f59e0b, #fbbf24); }

/* Suggestions */
.suggestion-box {
  margin-top: 16px;
  padding: 12px 16px;
  border-radius: 8px;
  display: flex;
  gap: 12px;
  align-items: flex-start;
}
.suggestion-box.warning { background: #fffbeb; border: 1px solid #fef3c7; color: #f59e0b; }
.suggestion-box.info { background: #eff6ff; border: 1px solid #dbeafe; color: #3b82f6; }
.suggestion-text { font-size: 0.85rem; line-height: 1.5; color: #1f2329; }

/* Manual Input */
.manual-input-section { margin-top: 16px; }
.toggle-input-btn {
  width: 100%;
  padding: 12px 16px;
  border: 1px dashed #d1d5db;
  border-radius: 8px;
  background: white;
  color: #646a73;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}
.input-fields { margin-top: 12px; padding: 16px; background: #f9fafb; border-radius: 8px; }
.form-group { margin-bottom: 12px; }
.form-group label { display: block; font-size: 0.85rem; color: #646a73; margin-bottom: 6px; }
.form-input, .form-textarea {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 0.9rem;
  outline: none;
}
.form-input:focus, .form-textarea:focus { border-color: #3370ff; box-shadow: 0 0 0 3px rgba(51, 112, 255, 0.1); }

/* Lead Overview */
.lead-overview { padding: 16px; background: #f9fafb; border-radius: 8px; margin-bottom: 20px; }
.overview-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
.lead-name { font-size: 1.1rem; font-weight: 600; color: #1f2329; margin: 0; }
.score-badge.high { color: #10b981; text-align: right; }
.score-value { font-size: 1.5rem; font-weight: 700; display: block; }
.score-breakdown { font-size: 0.75rem; color: #9ca3af; }
.overview-meta { display: flex; gap: 16px; font-size: 0.85rem; color: #646a73; }
.meta-item { display: flex; align-items: center; gap: 6px; }

/* Score Details */
.score-category { border: 1px solid #e5e7eb; border-radius: 8px; overflow: hidden; margin-top: 12px; }
.category-header { background: #f9fafb; padding: 10px 16px; display: flex; justify-content: space-between; border-bottom: 1px solid #e5e7eb; }
.category-name { font-weight: 600; color: #1f2329; }
.category-value { font-weight: 600; color: #10b981; }
.score-item { display: flex; align-items: center; padding: 8px 12px; gap: 12px; }
.item-name { font-weight: 500; color: #1f2329; flex: 1; }
.item-detail { font-size: 0.8rem; color: #646a73; }
.item-score { font-weight: 600; color: #10b981; }

/* Anomaly */
.anomaly-box { padding: 12px 16px; background: #fffbeb; border: 1px solid #fef3c7; border-radius: 8px; border-left: 3px solid #f59e0b; margin-top: 12px; }
.anomaly-type { font-weight: 600; color: #1f2329; margin-bottom: 4px; }
.anomaly-detail { font-size: 0.85rem; color: #78350f; margin-bottom: 4px; }
.anomaly-risk { font-size: 0.8rem; color: #f59e0b; font-weight: 500; }

/* Pricing */
.pricing-info { margin-bottom: 20px; }
.pricing-row { display: flex; justify-content: space-between; align-items: center; padding: 8px 0; border-bottom: 1px dashed #e5e7eb; }
.pricing-row.highlight { background: #f0fdf4; padding: 8px; border-radius: 4px; border-bottom: none; }
.pricing-value { font-weight: 600; color: #1f2329; }
.pricing-value.original { text-decoration: line-through; color: #9ca3af; }
.pricing-value.discounted { color: #10b981; font-size: 1.1rem; }
.discount-badge { background: #dcfce7; color: #16a34a; padding: 2px 6px; border-radius: 4px; font-size: 0.8rem; margin-left: 8px; }

/* Policy */
.policy-item { display: flex; justify-content: space-between; padding: 8px 12px; border: 1px solid #e5e7eb; border-radius: 6px; margin-top: 8px; }
.policy-item.active { border-color: #f59e0b; background: #fffbeb; }
.policy-status.required { color: #f59e0b; font-size: 0.8rem; font-weight: 600; }

.section-title {
  font-size: 0.95rem;
  font-weight: 600;
  color: #1f2329;
  margin: 0 0 12px 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.section-title.alert { color: #f59e0b; }
</style>
