import { useParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { Tabs, Spin, Alert } from 'antd';
import { projectsApi } from '../api/client';
import WorkflowPanel from '../components/workflow/WorkflowPanel';
import StoryViewer from '../components/content/StoryViewer';
import StoryboardViewer from '../components/content/StoryboardViewer';
import ReviewPanel from '../components/review/ReviewPanel';

export default function ProjectDetailPage() {
  const { id } = useParams<{ id: string }>();

  const { data: project, isLoading, error } = useQuery({
    queryKey: ['project', id],
    queryFn: () => projectsApi.get(id!),
    enabled: !!id,
  });

  if (isLoading) return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  if (error) return <Alert type="error" message="加载失败" description="无法加载项目信息" />;
  if (!project) return <Alert type="warning" message="项目不存在" />;

  const tabs = [
    { key: 'workflow', label: '工作流', children: <WorkflowPanel projectId={id!} /> },
    { key: 'story', label: '小说', children: <StoryViewer projectId={id!} /> },
    { key: 'storyboard', label: '分镜', children: <StoryboardViewer projectId={id!} /> },
    { key: 'review', label: '评审', children: <ReviewPanel projectId={id!} /> },
  ];

  return (
    <div>
      <h1 style={{ marginBottom: 4 }}>{project.theme}</h1>
      <p style={{ color: '#888', marginBottom: 16 }}>{project.description || '暂无描述'}</p>
      <Tabs defaultActiveKey="workflow" items={tabs} />
    </div>
  );
}
