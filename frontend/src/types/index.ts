export interface Project {
  id: string;
  theme: string;
  description: string | null;
  status: string;
  created_at: string;
  updated_at: string;
  target_audience?: string | null;
  style?: string | null;
  selling_point?: string | null;
}

export interface Story {
  id: string;
  project_id: string;
  version: number;
  world_setting: Record<string, unknown>;
  characters: Character[];
  outline: OutlineItem[];
  plot_nodes: PlotNode[];
  full_story: string;
  emotional_curve: EmotionalPoint[];
  hooks: string[];
  rhythm_optimized: boolean;
  status: string;
  created_at: string;
}

export interface Character {
  name: string;
  role: string;
  archetype: string;
  appearance: string;
  personality: string;
  background: string;
  motivation: string;
  arc: string;
}

export interface OutlineItem {
  chapter_number: number;
  title: string;
  summary: string;
  key_events: string[];
  emotional_beat: string;
}

export interface PlotNode {
  node_id: string;
  chapter: number;
  description: string;
  conflict: string;
  turning_point: string;
  character_focus: string;
  emotion: string;
  intensity: number;
}

export interface EmotionalPoint {
  position: string;
  emotion: string;
  intensity: number;
}

export interface Shot {
  shot_id: number;
  duration: number;
  scene: string;
  camera: string;
  character_action: string;
  voiceover: string;
  image_prompt: string;
  video_prompt: string;
  sound: string;
  subtitles: string[];
  emotional_label: string;
}

export interface Storyboard {
  id: string;
  project_id: string;
  story_id: string;
  version: number;
  shots: Shot[];
  total_duration: number | null;
  status: string;
  created_at: string;
}

export interface Review {
  id: string;
  project_id: string;
  target_type: string;
  target_id: string;
  score: number | null;
  problems: Problem[];
  suggestions: Record<string, unknown>[];
  origin: string;
  human_notes: string | null;
  rule_results: Record<string, RuleResult>;
  created_at: string;
}

export interface Problem {
  title: string;
  severity: string;
  detail: string;
}

export interface RuleResult {
  rule_name: string;
  name: string;
  weight: number;
  score: number;
  passed: boolean;
  issues: string[];
  raw_response: string;
}

export interface WorkflowStatus {
  project_id: string;
  current_state: string;
  is_waiting_for_human: boolean;
  human_node: string | null;
  latest_story: Story | null;
  latest_storyboard: Storyboard | null;
  latest_story_review: Review | null;
  latest_storyboard_review: Review | null;
  history: Array<Record<string, unknown>>;
}

export interface ProjectListResponse {
  items: Project[];
  total: number;
}

export const STATUS_LABELS: Record<string, string> = {
  draft: '草稿',
  story_generating: '正在生成小说',
  story_review: '等待审核小说',
  storyboard_generating: '正在生成分镜',
  storyboard_review: '等待审核分镜',
  video_generating: '正在生成视频',
  completed: '已完成',
};

export const STATUS_COLORS: Record<string, string> = {
  draft: 'default',
  story_generating: 'processing',
  story_review: 'warning',
  storyboard_generating: 'processing',
  storyboard_review: 'warning',
  video_generating: 'processing',
  completed: 'success',
};
