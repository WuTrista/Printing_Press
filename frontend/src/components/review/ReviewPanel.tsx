import { useQuery } from '@tanstack/react-query';
import { Spin, Alert, Card, Progress, Tag, Collapse, List, Typography } from 'antd';
import { reviewsApi } from '../../api/client';
import type { Review } from '../../types';

const { Text } = Typography;

interface Props { projectId: string; }

export default function ReviewPanel({ projectId }: Props) {
  const { data: reviews, isLoading } = useQuery<Review[]>({
    queryKey: ['reviews', projectId],
    queryFn: () => reviewsApi.list(projectId),
  });

  if (isLoading) return <Spin style={{ display: 'block', margin: '40px auto' }} />;
  if (!reviews?.length) return <Alert type="info" message="暂无评审记录" description="工作流运行后会自动生成评审" />;

  return (
    <div>
      {reviews.map((review) => (
        <Card key={review.id} style={{ marginBottom: 16 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
            <div>
              <Tag color="blue">{review.target_type === 'story' ? '小说评审' : '分镜评审'}</Tag>
              <Tag>{review.origin === 'auto' ? '自动' : '人工'}</Tag>
              <Text type="secondary" style={{ marginLeft: 8 }}>
                {new Date(review.created_at).toLocaleString()}
              </Text>
            </div>
          </div>

          <div style={{ textAlign: 'center', marginBottom: 16 }}>
            <Progress
              type="circle"
              percent={review.score ?? 0}
              status={review.score != null && review.score >= 70 ? 'success' : 'exception'}
            />
          </div>

          {review.problems && review.problems.length > 0 && (
            <Card title="问题列表" size="small" style={{ marginBottom: 12 }}>
              <List
                size="small"
                dataSource={review.problems}
                renderItem={(p, i) => (
                  <List.Item key={i}>
                    <div>
                      <Tag color={
                        p.severity === 'high' ? 'red' : p.severity === 'medium' ? 'orange' : 'blue'
                      }>
                        {p.severity}
                      </Tag>
                      <Text>{p.title || p.detail}</Text>
                    </div>
                  </List.Item>
                )}
              />
            </Card>
          )}

          {review.suggestions && review.suggestions.length > 0 && (
            <Card title="优化建议" size="small" style={{ marginBottom: 12 }}>
              <List
                size="small"
                dataSource={review.suggestions as Array<Record<string, string>>}
                renderItem={(s, i) => (
                  <List.Item key={i}>
                    <Text>{s.type ? `${s.type}: ${s.description}` : JSON.stringify(s)}</Text>
                  </List.Item>
                )}
              />
            </Card>
          )}

          {review.rule_results && Object.keys(review.rule_results).length > 0 && (
            <Collapse items={[{
              key: 'rules',
              label: '规则评审详情',
              children: Object.entries(review.rule_results).map(([key, result]) => (
                <div key={key} style={{ marginBottom: 12 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <Text strong>{result.name}</Text>
                    <div>
                      <Tag color={result.passed ? 'green' : 'red'}>{result.passed ? '通过' : '未通过'}</Tag>
                      <Text>得分: {result.score} / 权重: {result.weight}</Text>
                    </div>
                  </div>
                  {result.issues.length > 0 && (
                    <List size="small" dataSource={result.issues} renderItem={(issue: string) => (
                      <List.Item><Text type="warning">{issue}</Text></List.Item>
                    )} />
                  )}
                </div>
              )),
            }]} />
          )}
        </Card>
      ))}
    </div>
  );
}
