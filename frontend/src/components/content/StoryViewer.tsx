import { useQuery } from '@tanstack/react-query';
import { Spin, Alert, Card, Descriptions, Tag, Typography } from 'antd';
import { storiesApi } from '../../api/client';
import type { Story } from '../../types';

const { Paragraph } = Typography;

interface Props { projectId: string; }

export default function StoryViewer({ projectId }: Props) {
  const { data: story, isLoading, error } = useQuery<Story>({
    queryKey: ['story', projectId],
    queryFn: () => storiesApi.getLatest(projectId),
  });

  if (isLoading) return <Spin style={{ display: 'block', margin: '40px auto' }} />;
  if (error) return <Alert type="info" message="暂无小说内容" description="请先启动工作流生成小说" />;
  if (!story) return <Alert type="info" message="暂无小说内容" />;

  return (
    <div>
      <Descriptions bordered size="small" column={2} style={{ marginBottom: 24 }}>
        <Descriptions.Item label="版本">v{story.version}</Descriptions.Item>
        <Descriptions.Item label="状态">
          <Tag color="blue">{story.status}</Tag>
        </Descriptions.Item>
        <Descriptions.Item label="节奏优化">{story.rhythm_optimized ? '已完成' : '未优化'}</Descriptions.Item>
        <Descriptions.Item label="创建时间">{new Date(story.created_at).toLocaleString()}</Descriptions.Item>
      </Descriptions>

      {story.world_setting && Object.keys(story.world_setting).length > 0 && (
        <Card title="世界观" size="small" style={{ marginBottom: 16 }}>
          <Descriptions size="small" column={2}>
            {Object.entries(story.world_setting as Record<string, string>).map(([k, v]) => (
              <Descriptions.Item key={k} label={k}>{typeof v === 'string' ? v : JSON.stringify(v)}</Descriptions.Item>
            ))}
          </Descriptions>
        </Card>
      )}

      {story.characters.length > 0 && (
        <Card title="人物设定" size="small" style={{ marginBottom: 16 }}>
          {story.characters.map((c, i) => (
            <Card key={i} type="inner" title={`${c.name} — ${c.role}`} size="small" style={{ marginBottom: 8 }}>
              <Descriptions size="small" column={2}>
                <Descriptions.Item label="性格">{c.personality}</Descriptions.Item>
                <Descriptions.Item label="外貌">{c.appearance}</Descriptions.Item>
                <Descriptions.Item label="背景" span={2}>{c.background}</Descriptions.Item>
                <Descriptions.Item label="动机">{c.motivation}</Descriptions.Item>
                <Descriptions.Item label="角色弧">{c.arc}</Descriptions.Item>
              </Descriptions>
            </Card>
          ))}
        </Card>
      )}

      {story.outline.length > 0 && (
        <Card title="故事大纲" size="small" style={{ marginBottom: 16 }}>
          {story.outline.map((o, i) => (
            <Card key={i} type="inner" title={`第${o.chapter_number}章：${o.title}`} size="small" style={{ marginBottom: 8 }}>
              <Paragraph>{o.summary}</Paragraph>
              <Paragraph type="secondary">情绪：{o.emotional_beat}</Paragraph>
              <div>
                {o.key_events.map((e, j) => <Tag key={j}>{e}</Tag>)}
              </div>
            </Card>
          ))}
        </Card>
      )}

      <Card title="正文" style={{ marginBottom: 16 }}>
        {story.full_story.split('\n').filter(Boolean).map((p, i) => (
          <Paragraph key={i}>{p}</Paragraph>
        ))}
      </Card>

      {story.hooks.length > 0 && (
        <Card title="钩子" size="small" style={{ marginBottom: 16 }}>
          {story.hooks.map((h, i) => <Tag key={i} style={{ marginBottom: 8 }}>{h}</Tag>)}
        </Card>
      )}

      {story.emotional_curve.length > 0 && (
        <Card title="情绪曲线" size="small">
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            {story.emotional_curve.map((ep, i) => (
              <div key={i} style={{
                display: 'flex', flexDirection: 'column', alignItems: 'center',
                padding: 8, border: '1px solid #d9d9d9', borderRadius: 4, minWidth: 80,
              }}>
                <span style={{ fontSize: 12, color: '#888' }}>{ep.position}</span>
                <span>{ep.emotion}</span>
                <span>强度: {ep.intensity}/10</span>
              </div>
            ))}
          </div>
        </Card>
      )}
    </div>
  );
}
