import { useEffect, useState } from "react";
import { Card, List, Tag, Typography, Empty, Spin } from "antd";
import {
  PlusCircleOutlined,
  EditOutlined,
  DeleteOutlined,
  UploadOutlined,
  DownloadOutlined,
} from "@ant-design/icons";
import dayjs from "dayjs";
import api from "../api/client";

const { Title, Text } = Typography;

interface HistoryItem {
  id: number;
  action: string;
  target_type: string;
  target_name: string;
  detail: string;
  created_at: string;
}

const ACTION_CONFIG: Record<string, { color: string; icon: React.ReactNode }> = {
  CREATE: { color: "green", icon: <PlusCircleOutlined /> },
  UPDATE: { color: "blue", icon: <EditOutlined /> },
  DELETE: { color: "red", icon: <DeleteOutlined /> },
  UPLOAD: { color: "purple", icon: <UploadOutlined /> },
  DOWNLOAD: { color: "cyan", icon: <DownloadOutlined /> },
};

const TARGET_LABELS: Record<string, string> = {
  item: "품목",
  color: "색상",
  column_rule: "컬럼 룰",
  name_template: "명칭 템플릿",
  erp_export: "ERP 내보내기",
};

export default function HomePage() {
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/history/", { params: { limit: 50 } })
      .then((res) => setHistory(res.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <Title level={3} style={{ marginBottom: 24 }}>
        시스템 업데이트 이력
      </Title>
      <Card>
        {loading ? (
          <div style={{ textAlign: "center", padding: 40 }}>
            <Spin size="large" />
          </div>
        ) : history.length === 0 ? (
          <Empty description="아직 이력이 없습니다" />
        ) : (
          <List
            dataSource={history}
            renderItem={(item) => {
              const config = ACTION_CONFIG[item.action] || {
                color: "default",
                icon: null,
              };
              return (
                <List.Item>
                  <List.Item.Meta
                    avatar={config.icon}
                    title={
                      <span>
                        <Tag color={config.color}>{item.action}</Tag>
                        <Tag>{TARGET_LABELS[item.target_type] || item.target_type}</Tag>
                        <Text strong>{item.target_name}</Text>
                      </span>
                    }
                    description={
                      <span>
                        {item.detail}
                        <Text
                          type="secondary"
                          style={{ marginLeft: 12, fontSize: 12 }}
                        >
                          {dayjs(item.created_at).format("YYYY-MM-DD HH:mm")}
                        </Text>
                      </span>
                    }
                  />
                </List.Item>
              );
            }}
          />
        )}
      </Card>
    </div>
  );
}
