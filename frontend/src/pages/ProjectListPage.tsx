import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Button, Card, Modal, Form, Input, Space, Tag, Popconfirm, Empty } from 'antd';
import { PlusOutlined, DeleteOutlined, RightOutlined } from '@ant-design/icons';
import { projectsApi } from '../api/client';
import { STATUS_LABELS, STATUS_COLORS, type Project } from '../types';

export default function ProjectListPage() {
  const [modalOpen, setModalOpen] = useState(false);
  const [form] = Form.useForm();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const { data } = useQuery({
    queryKey: ['projects'],
    queryFn: () => projectsApi.list(),
  });

  const createMutation = useMutation({
    mutationFn: (values: { theme: string; description?: string }) => projectsApi.create(values),
    onSuccess: (newProject: Project) => {
      queryClient.invalidateQueries({ queryKey: ['projects'] });
      setModalOpen(false);
      form.resetFields();
      navigate(`/projects/${newProject.id}`);
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => projectsApi.delete(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['projects'] }),
  });

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <h1>项目管理</h1>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>
          创建项目
        </Button>
      </div>

      {data?.items?.length === 0 && <Empty description="还没有项目，点击右上角创建一个吧" />}

      <Space direction="vertical" style={{ width: '100%' }} size="middle">
        {data?.items?.map((project: Project) => (
          <Card
            key={project.id}
            hoverable
            onClick={() => navigate(`/projects/${project.id}`)}
            extra={
              <Popconfirm
                title="确认删除？"
                onConfirm={(e) => { e?.stopPropagation(); deleteMutation.mutate(project.id); }}
                onCancel={(e) => e?.stopPropagation()}
              >
                <Button type="text" danger icon={<DeleteOutlined />} onClick={(e) => e.stopPropagation()} />
              </Popconfirm>
            }
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <h3 style={{ margin: 0 }}>{project.theme}</h3>
                <p style={{ margin: '4px 0', color: '#888' }}>{project.description || '暂无描述'}</p>
              </div>
              <Space>
                <Tag color={STATUS_COLORS[project.status]}>{STATUS_LABELS[project.status] || project.status}</Tag>
                <RightOutlined />
              </Space>
            </div>
          </Card>
        ))}
      </Space>

      <Modal
        title="创建新项目"
        open={modalOpen}
        onCancel={() => { setModalOpen(false); form.resetFields(); }}
        onOk={() => form.submit()}
        confirmLoading={createMutation.isPending}
      >
        <Form form={form} layout="vertical" onFinish={createMutation.mutate}>
          <Form.Item name="theme" label="主题" rules={[{ required: true, message: '请输入主题' }]}>
            <Input.TextArea placeholder="输入故事主题，例如：末世中女孩捡到一只会说话的猫" rows={3} maxLength={500} />
          </Form.Item>
          <Form.Item name="description" label="补充说明">
            <Input.TextArea placeholder="可选：补充更多细节说明" rows={2} maxLength={2000} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
