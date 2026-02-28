// api_schema.ts
// This file defines the shared data structures and API contracts between Frontend and Backend (Agents).

/**
 * Common Enums & Types
 */

export type AgentType = 'data' | 'sdr' | 'sales';
export type AgentStatus = 'idle' | 'active' | 'running' | 'completed' | 'pending';

/**
 * --- User Context ---
 */
export interface UserProfile {
  id: string;
  name: string;
  avatar: string;
  role?: string;
  email?: string;
}

/**
 * --- Lead / Customer Entity ---
 * Represents a potential or existing customer.
 * Used in Data Agent (mining), SDR Agent (scoring), and Sales Agent (opportunity).
 */
export interface Lead {
  id: string; // Unique identifier (e.g., L001, UUID)
  company: string;
  industry?: string;
  region?: string;
  website?: string;
  
  // Contact Person Info
  contactName?: string;
  contactTitle?: string;
  contactPhone?: string;
  contactEmail?: string;

  // Business Signals (Data/SDR Agent)
  signals?: AgentSignal[];
  
  // Scoring (SDR Agent)
  aiScore: number; // 0-100
  intentLevel: 'high' | 'medium' | 'low'; // Derived from score
  
  // Pipeline Status
  stage?: string; // e.g., 'New', 'Qualified', 'Negotiation'
  status?: 'high-intent' | 'need-confirm' | 'contact' | 'in-progress' | 'lost' | 'won';
  
  // AI Analysis (Textual summaries)
  aiProfile?: string; // Summary of the company
  aiStrategy?: string; // Suggested approach
  aiInsight?: string; // Key takeaway
  
  // Meta
  lastActivity?: string; // Human readable time, e.g. "10 mins ago"
  ownerId?: string;
  createdAt?: string;
  updatedAt?: string;
}

/**
 * --- AI Signal ---
 * A specific signal detected by agents (e.g., "Visited Pricing Page", "Hiring Sales")
 */
export interface AgentSignal {
  type: 'hot' | 'risk' | 'action' | 'info' | 'view' | 'inactive';
  text: string;
  icon?: string; // Lucide icon name or emoji
  timestamp?: string;
  scoreImpact?: number; // How much this signal contributed to the score
}

/**
 * --- Opportunity / Sales Focus ---
 * A specialized view of a Lead for the Sales Agent workflow.
 */
export interface Opportunity extends Lead {
  productNeed?: string;
  budget?: string;
  decisionTime?: string;
  competitors?: string;
  painPoints?: string[];
  
  // Sales Agent Specifics
  nextAction?: AIActionSuggestion;
  winProbability?: number; // 0-100
  timeline?: TimelineEvent[];
}

/**
 * --- AI Action Suggestion ---
 * Suggested next step for the salesperson.
 */
export interface AIActionSuggestion {
  type: 'email' | 'call' | 'meeting' | 'research';
  title: string;
  reason: string;
  draftContent?: string; // Pre-generated draft if available
}

/**
 * --- Timeline Event ---
 * Historical interactions or system events for a customer.
 */
export interface TimelineEvent {
  id: string;
  type: 'email' | 'call' | 'meeting' | 'system' | 'web_visit' | 'download';
  title: string;
  description?: string;
  timestamp: string;
  actor?: 'user' | 'customer' | 'system';
}

/**
 * --- Agent Task / Workflow ---
 * Represents a job submitted to an agent.
 */
export interface AgentTask {
  id: string;
  agentType: AgentType;
  status: 'queued' | 'processing' | 'completed' | 'failed';
  input: Record<string, any>; // Flexible input parameters
  result?: any; // Result payload
  progress?: number; // 0-100
  logs?: string[]; // Execution logs
  createdAt: string;
}

/**
 * --- Chat / Conversation ---
 * Structure for the Chat Interface (Copilot).
 */
export interface ChatMessage {
  id: string;
  role: 'user' | 'ai' | 'system';
  content: string | StructuredContent;
  contentType: 'text' | 'markdown' | 'structured' | 'progress';
  timestamp: string;
  agentType?: AgentType; // Which agent generated this?
  
  // References
  relatedLeadId?: string;
  relatedTaskId?: string;
}

/**
 * --- Structured Content in Chat ---
 * For rich UI elements in chat (tables, cards, etc.)
 */
export interface StructuredContent {
  type: 'lead_list' | 'action_card' | 'analysis_report';
  title?: string;
  data: any; // Dynamic payload based on type
  actions?: ChatAction[]; // Interactive buttons
}

export interface ChatAction {
  label: string;
  actionId: string; // ID to send back to backend
  payload?: any;
  style?: 'primary' | 'secondary' | 'outline';
}

/**
 * --- API Responses ---
 * Standard wrappers for API responses.
 */
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: {
    code: string;
    message: string;
    details?: any;
  };
  meta?: {
    page?: number;
    limit?: number;
    total?: number;
    requestId?: string;
  };
}
