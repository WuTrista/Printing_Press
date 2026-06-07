import { useEffect, useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Button, Card, Space, Spin, Tag, Alert, Modal, Input } from 'antd';
import { PlayCircleOutlined, CheckOutlined, CloseOutlined } from '@ant-design/icons';
import { workflowApi } from '../../api/client';
import { type WorkflowStatus } from '../../types';

const STEPS = [
  { key: 'draft', label: '草稿' },
  { key: 'story_generating', label: '生成小说' },
  { key: 'story_review', label: '审核小说' },
  { key: 'storyboard_generating', label: '生成分镜' },
  { key: 'storyboard_review', label: '审核分镜' },
  { key: 'video_generating', label: '生成视频' },
  { key: 'completed', label: '完成' },
];

interface Props { projectId: string; }

export default function WorkflowPanel({ projectId }: Props) {
  const queryClient = useQueryClient();
  const [rejectModal, setRejectModal] = useState(false);
  const [modifications, setModifications] = useState('');
  const [pollInterval, setPollInterval] = useState<number | false>(false);

  const { data: status, isLoading } = useQuery<WorkflowStatus>({
    queryKey: ['workflow-status', projectId],
    queryFn: () => workflowApi.status(projectId),
    refetchInterval: pollInterval,
  });

  useEffect(() => {
    const running = status?.current_state?.includes('generating');
    setPollInterval(running ? 3000 : false);
  }, [status?.current_state]);

  const startMutation = useMutation({
    mutationFn: () => workflowApi.start(projectId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workflow-status', projectId] });
      setPollInterval(3000);
    },
  });

  const confirmMutation = useMutation({
    mutationFn: (decision: { decision: string; modifications?: string }) =>
      workflowApi.confirm(projectId, decision),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workflow-status', projectId] });
      setPollInterval(3000);
      setRejectModal(false);
      setModifications('');
    },
  });

  const currentStepIdx = STEPS.findIndex(s => s.key === status?.current_state);

  return (
    <div>
      <Space style={{ marginBottom: 24 }}>
        <Button
          type="primary"
          icon={<PlayCircleOutlined />}
          onClick={() => startMutation.mutate()}
          loading={startMutation.isPending}
          disabled={status?.current_state === 'completed'}
        >
          {status?.current_state === 'draft' ? '启动工作流' : '重新运行'}
        </Button>
      </Space>

      <div style={{ display: 'flex', alignItems: 'center', marginBottom: 24, overflow: 'auto', padding: '8px 0' }}>
        {STEPS.map((step, idx) => (
          <div key={step.key} style={{ display: 'flex', alignItems: 'center' }}>
            <Tag
              color={
                idx < currentStepIdx ? 'green' :
                idx === currentStepIdx ? (status?.is_waiting_for_human ? 'orange' : 'blue') :
                'default'
              }
              style={{ padding: '4px 12px', fontSize: 14 }}
            >
              {idx === currentStepIdx && isLoading ? <Spin size="small" /> : null}
              {step.label}
            </Tag>
            {idx < STEPS.length - 1 && (
              <div style={{ width: 40, height: 2, background: idx < currentStepIdx ? '#52c41a' : '#d9d9d9', margin: '0 4px' }} />
            )}
          </div>
        ))}
      </div>

      {startMutation.isError && (
        <Alert type="error" message="启动失败" description={String(startMutation.error)} style={{ marginBottom: 16 }} />
      )}

      {confirmMutation.isError && (
        <Alert type="error" message="操作失败" description={String(confirmMutation.error)} style={{ marginBottom: 16 }} />
      )}

      {status?.is_waiting_for_human && (
        <Card
          title={status.human_node === 'story' ? '请审核小说' : '请审核分镜'}
          style={{ border: '2px solid #faad14' }}
          extra={
            <Space>
              <Button
                type="primary"
                icon={<CheckOutlined />}
                onClick={() => confirmMutation.mutate({ decision: 'approve' })}
                loading={confirmMutation.isPending}
              >
                批准继续
              </Button>
              <Button
                danger
                icon={<CloseOutlined />}
                onClick={() => setRejectModal(true)}
              >
                拒绝，返回修改
              </Button>
            </Space>
          }
        >
          <p>请查看生成的内容，决定是否通过。</p>
          {status.latest_story_review && (
            <div>自动评审得分：<strong>{status.latest_story_review.score} / 100</strong></div>
          )}
          {status.latest_storyboard_review && (
            <div>自动评审得分：<strong>{status.latest_storyboard_review.score} / 100</strong></div>
          )}
        </Card>
      )}

      {status?.current_state === 'completed' && (
        <Alert type="success" message="项目已完成！" description="所有阶段已完成，视频生成将在后续版本中实现。" />
      )}

      <Modal
        title="修改意见"
        open={rejectModal}
        onOk={() => confirmMutation.mutate({ decision: 'reject', modifications })}
        onCancel={() => setRejectModal(false)}
        confirmLoading={confirmMutation.isPending}
      >
        <Input.TextArea
          rows={4}
          placeholder="请说明需要修改的地方（选填）"
          value={modifications}
          onChange={e => setModifications(e.target.value)}
        />
      </Modal>
    </div>
  );
}
