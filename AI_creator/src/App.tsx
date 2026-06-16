import { Layout, Menu, Button, Card, Statistic, Row, Col } from 'antd'
import {
  HomeOutlined,
  BarChartOutlined,
  DollarOutlined,
  SettingOutlined,
  UploadOutlined,
} from '@ant-design/icons'
import './App.css'

const { Header, Sider, Content } = Layout

function App() {
  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ background: '#fff', padding: '0 24px', display: 'flex', alignItems: 'center', borderBottom: '1px solid #e3e5e7' }}>
        <div style={{ fontSize: '18px', fontWeight: 600, color: '#18191c', display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span>🎨</span>
          <span>AI动画创作中心</span>
        </div>
      </Header>
      
      <Layout>
        <Sider width={200} style={{ background: '#fff', borderRight: '1px solid #e3e5e7' }}>
          <div style={{ padding: '16px' }}>
            <Button type="primary" block icon={<UploadOutlined />} style={{ background: '#00a1d6' }}>
              发布作品
            </Button>
          </div>
          <Menu
            mode="inline"
            defaultSelectedKeys={['1']}
            style={{ borderRight: 0 }}
            items={[
              { key: '1', icon: <HomeOutlined />, label: '首页' },
              { key: '2', icon: <BarChartOutlined />, label: '数据中心' },
              { key: '3', icon: <DollarOutlined />, label: '结算管理' },
              { key: '4', icon: <SettingOutlined />, label: '账号管理' },
            ]}
          />
        </Sider>
        
        <Content style={{ padding: '24px', background: '#f1f2f3' }}>
          <Row gutter={16} style={{ marginBottom: '24px' }}>
            <Col span={6}>
              <Card>
                <Statistic title="本月预估收益" value={2580} prefix="¥" />
              </Card>
            </Col>
            <Col span={6}>
              <Card>
                <Statistic title="激励剧集数" value={12} />
              </Card>
            </Col>
            <Col span={6}>
              <Card>
                <Statistic title="累计更新集数" value={36} />
              </Card>
            </Col>
            <Col span={6}>
              <Card>
                <Statistic title="累计创作积分" value={2580} valueStyle={{ color: '#00b5e5' }} />
              </Card>
            </Col>
          </Row>
          
          <Card title="我的激励剧集">
            <p>项目初始化完成，开始开发吧！</p>
            <p>编辑 <code>src/App.tsx</code> 开始自定义页面内容</p>
          </Card>
        </Content>
      </Layout>
    </Layout>
  )
}

export default App