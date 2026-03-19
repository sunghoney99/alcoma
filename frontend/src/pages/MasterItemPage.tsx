import { useEffect, useState } from "react";
import {
  Card,
  Table,
  Button,
  Modal,
  Form,
  Input,
  Space,
  message,
  Popconfirm,
  Upload,
  Typography,
} from "antd";
import {
  PlusOutlined,
  EditOutlined,
  DeleteOutlined,
  UploadOutlined,
} from "@ant-design/icons";
import api from "../api/client";

const { Title } = Typography;

interface ItemRecord {
  id: number;
  item_code: string;
  item_name_kr: string;
  item_name_en: string;
  series_code: string;
  series_name_kr: string;
  series_name_en: string;
  item_group: string;
}

export default function MasterItemPage() {
  const [items, setItems] = useState<ItemRecord[]>([]);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingItem, setEditingItem] = useState<ItemRecord | null>(null);
  const [form] = Form.useForm();

  const fetchItems = () => {
    setLoading(true);
    api
      .get("/master/items")
      .then((res) => setItems(res.data))
      .catch(() => message.error("품목 목록 조회 실패"))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchItems();
  }, []);

  const handleSave = async () => {
    try {
      const values = await form.validateFields();
      if (editingItem) {
        await api.put(`/master/items/${editingItem.id}`, values);
        message.success("수정 완료");
      } else {
        await api.post("/master/items", values);
        message.success("등록 완료");
      }
      setModalOpen(false);
      form.resetFields();
      setEditingItem(null);
      fetchItems();
    } catch (err: any) {
      if (err?.response?.data?.detail) {
        message.error(err.response.data.detail);
      }
    }
  };

  const handleDelete = async (id: number) => {
    await api.delete(`/master/items/${id}`);
    message.success("삭제 완료");
    fetchItems();
  };

  const handleUpload = async (file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    try {
      const res = await api.post("/master/items/upload", formData);
      message.success(`신규 ${res.data.created}건, 수정 ${res.data.updated}건`);
      fetchItems();
    } catch (err: any) {
      console.error("품목 업로드 에러:", err);
      const detail = err?.response?.data?.detail;
      message.error(detail || `엑셀 업로드 실패: ${err?.message || "알 수 없는 오류"}`);
    }
    return false;
  };

  const columns = [
    { title: "품목코드", dataIndex: "item_code", width: 120 },
    { title: "단품명칭(한)", dataIndex: "item_name_kr", width: 160 },
    { title: "단품명칭(영)", dataIndex: "item_name_en", width: 160 },
    { title: "시리즈코드", dataIndex: "series_code", width: 100 },
    { title: "시리즈명(한)", dataIndex: "series_name_kr", width: 140 },
    { title: "시리즈명(영)", dataIndex: "series_name_en", width: 140 },
    { title: "품목그룹", dataIndex: "item_group", width: 100 },
    {
      title: "관리",
      width: 120,
      render: (_: any, record: ItemRecord) => (
        <Space>
          <Button
            size="small"
            icon={<EditOutlined />}
            onClick={() => {
              setEditingItem(record);
              form.setFieldsValue(record);
              setModalOpen(true);
            }}
          />
          <Popconfirm title="삭제하시겠습니까?" onConfirm={() => handleDelete(record.id)}>
            <Button size="small" danger icon={<DeleteOutlined />} />
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <Title level={3} style={{ marginBottom: 24 }}>
        품목 마스터 관리
      </Title>
      <Card
        extra={
          <Space>
            <Upload accept=".xlsx,.xls" showUploadList={false} beforeUpload={handleUpload}>
              <Button icon={<UploadOutlined />}>엑셀 일괄 업로드</Button>
            </Upload>
            <Button
              type="primary"
              icon={<PlusOutlined />}
              onClick={() => {
                setEditingItem(null);
                form.resetFields();
                setModalOpen(true);
              }}
            >
              품목 등록
            </Button>
          </Space>
        }
      >
        <Table
          dataSource={items}
          columns={columns}
          rowKey="id"
          loading={loading}
          scroll={{ x: "max-content" }}
          size="small"
          pagination={{ pageSize: 15 }}
        />
      </Card>

      <Modal
        title={editingItem ? "품목 수정" : "품목 등록"}
        open={modalOpen}
        onOk={handleSave}
        onCancel={() => {
          setModalOpen(false);
          setEditingItem(null);
          form.resetFields();
        }}
        okText="저장"
        cancelText="취소"
      >
        <Form form={form} layout="vertical">
          <Form.Item name="item_code" label="품목코드" rules={[{ required: true, message: "필수" }]}>
            <Input disabled={!!editingItem} />
          </Form.Item>
          <Form.Item name="item_name_kr" label="단품명칭(한글)" rules={[{ required: true, message: "필수" }]}>
            <Input />
          </Form.Item>
          <Form.Item name="item_name_en" label="단품명칭(영문)">
            <Input />
          </Form.Item>
          <Form.Item name="series_code" label="시리즈코드">
            <Input />
          </Form.Item>
          <Form.Item name="series_name_kr" label="시리즈명(한글)">
            <Input />
          </Form.Item>
          <Form.Item name="series_name_en" label="시리즈명(영문)">
            <Input />
          </Form.Item>
          <Form.Item name="item_group" label="품목그룹">
            <Input />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
