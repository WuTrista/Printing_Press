import { useQuery } from '@tanstack/react-query';
import { Card, Space, Tag, Empty } from 'antd';
import { projectsApi } from '../api/client';
import { STATUS_LABELS, STATUS_COLORS, type Project } from '../types';

export default function HistoryPage() {
  const { data } = useQuery({
    queryKey: ['projects', 'completed'],
    queryFn: () => projectsApi.list({ status: 'completed' }),
  });

  return (
    <div>
      <h1 style={{ marginBottom: 24 }}>历史记录</h1>
      {data?.items?.length === 0 && <Empty description="暂无已完成的项目" />}
      <Space direction="vertical" style={{ width: '100%' }} size="middle">
        {data?.items?.map((project: Project) => (
          <Card key={project.id}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <h3 style={{ margin: 0 }}>{project.theme}</h3>
                <p style={{ margin: '4px 0', color: '#888' }}>{project.description || '-'}</p>
              </div>
              <Tag color={STATUS_COLORS[project.status]}>{STATUS_LABELS[project.status] || project.status}</Tag>
            </div>
          </Card>
        ))}
      </Space>
    </div>
  );
}
