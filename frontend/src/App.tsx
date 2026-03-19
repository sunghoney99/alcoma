import { Routes, Route, useNavigate, useLocation } from "react-router-dom";
import { Layout, Menu } from "antd";
import {
  HomeOutlined,
  UploadOutlined,
  SettingOutlined,
  DatabaseOutlined,
  FileTextOutlined,
  BuildOutlined,
} from "@ant-design/icons";
import HomePage from "./pages/HomePage";
import UploadPage from "./pages/UploadPage";
import MasterItemPage from "./pages/MasterItemPage";
import MasterColorPage from "./pages/MasterColorPage";
import ColumnRulePage from "./pages/ColumnRulePage";
import NameTemplatePage from "./pages/NameTemplatePage";

const { Sider, Content, Header } = Layout;

function App() {
  const navigate = useNavigate();
  const location = useLocation();

  const menuItems = [
    { key: "/", icon: <HomeOutlined />, label: "홈" },
    { key: "/upload", icon: <UploadOutlined />, label: "코드 변환" },
    {
      key: "admin",
      icon: <SettingOutlined />,
      label: "어드민",
      children: [
        { key: "/admin/items", icon: <DatabaseOutlined />, label: "품목 마스터" },
        { key: "/admin/colors", icon: <DatabaseOutlined />, label: "색상 마스터" },
        { key: "/admin/rules", icon: <FileTextOutlined />, label: "컬럼 룰 설정" },
        { key: "/admin/templates", icon: <BuildOutlined />, label: "명칭 조합 빌더" },
      ],
    },
  ];

  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Sider width={220} breakpoint="lg" collapsedWidth={80}>
        <div className="logo">ALCOMA</div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
        />
      </Sider>
      <Layout>
        <Header
          style={{
            background: "#fff",
            padding: "0 24px",
            fontSize: 16,
            fontWeight: 500,
            borderBottom: "1px solid #f0f0f0",
            display: "flex",
            alignItems: "center",
          }}
        >
          Alloso Code Master
        </Header>
        <Content className="site-layout-content">
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/upload" element={<UploadPage />} />
            <Route path="/admin/items" element={<MasterItemPage />} />
            <Route path="/admin/colors" element={<MasterColorPage />} />
            <Route path="/admin/rules" element={<ColumnRulePage />} />
            <Route path="/admin/templates" element={<NameTemplatePage />} />
          </Routes>
        </Content>
      </Layout>
    </Layout>
  );
}

export default App;
