import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import { Layout, Menu } from 'antd';
import { FileTextOutlined, HistoryOutlined } from '@ant-design/icons';

const { Sider, Content } = Layout;

export default function AppLayout() {
  const navigate = useNavigate();
  const location = useLocation();

  const selectedKey = location.pathname.startsWith('/history') ? '/history' : '/projects';

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider theme="dark" width={200}>
        <div style={{ color: 'white', padding: '16px', fontSize: 18, fontWeight: 'bold', textAlign: 'center' }}>
          Printing Press
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[selectedKey]}
          onClick={({ key }) => navigate(key)}
          items={[
            { key: '/projects', icon: <FileTextOutlined />, label: '项目管理' },
            { key: '/history', icon: <HistoryOutlined />, label: '历史记录' },
          ]}
        />
      </Sider>
      <Layout>
        <Content style={{ padding: 24, background: '#f5f5f5' }}>
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  );
}
