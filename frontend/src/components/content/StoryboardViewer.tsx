import { useQuery } from '@tanstack/react-query';
import { Spin, Alert, Card, Tag, Descriptions, Typography } from 'antd';
import { storyboardsApi } from '../../api/client';
import type { Storyboard } from '../../types';

const { Text } = Typography;

interface Props { projectId: string; }

export default function StoryboardViewer({ projectId }: Props) {
  const { data: sb, isLoading, error } = useQuery<Storyboard>({
    queryKey: ['storyboard', projectId],
    queryFn: () => storyboardsApi.getLatest(projectId),
  });

  if (isLoading) return <Spin style={{ display: 'block', margin: '40px auto' }} />;
  if (error) return <Alert type="info" message="暂无分镜内容" description="请先生成小说并通过审核" />;
  if (!sb) return <Alert type="info" message="暂无分镜内容" />;

  return (
    <div>
      <Descriptions bordered size="small" column={3} style={{ marginBottom: 24 }}>
        <Descriptions.Item label="版本">v{sb.version}</Descriptions.Item>
        <Descriptions.Item label="总时长">{sb.total_duration ?? '-'}秒</Descriptions.Item>
        <Descriptions.Item label="镜头数">{sb.shots.length}</Descriptions.Item>
      </Descriptions>

      {sb.shots.map((shot) => (
        <Card
          key={shot.shot_id}
          size="small"
          title={`镜头 ${shot.shot_id} — ${shot.duration}秒`}
          style={{ marginBottom: 12 }}
          extra={<Tag color="purple">{shot.emotional_label}</Tag>}
        >
          <Descriptions size="small" column={2}>
            <Descriptions.Item label="场景">{shot.scene}</Descriptions.Item>
            <Descriptions.Item label="运镜">{shot.camera}</Descriptions.Item>
            <Descriptions.Item label="动作" span={2}>{shot.character_action}</Descriptions.Item>
            <Descriptions.Item label="旁白" span={2}>
              <Text italic>"{shot.voiceover}"</Text>
            </Descriptions.Item>
            <Descriptions.Item label="音效">{shot.sound}</Descriptions.Item>
            <Descriptions.Item label="字幕">
              {shot.subtitles.map((s, i) => <Tag key={i}>{s}</Tag>)}
            </Descriptions.Item>
            <Descriptions.Item label="画面提示(EN)" span={2}>
              <Text code>{shot.image_prompt}</Text>
            </Descriptions.Item>
          </Descriptions>
        </Card>
      ))}
    </div>
  );
}
