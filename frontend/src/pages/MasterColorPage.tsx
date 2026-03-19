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

interface ColorRecord {
  id: number;
  color_code: string;
  color_name_kr: string;
  color_name_en: string;
  material_code: string;
  material_name_kr: string;
  material_name_en: string;
}

export default function MasterColorPage() {
  const [colors, setColors] = useState<ColorRecord[]>([]);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingColor, setEditingColor] = useState<ColorRecord | null>(null);
  const [form] = Form.useForm();

  const fetchColors = () => {
    setLoading(true);
    api
      .get("/master/colors")
      .then((res) => setColors(res.data))
      .catch(() => message.error("색상 목록 조회 실패"))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchColors();
  }, []);

  const handleSave = async () => {
    try {
      const values = await form.validateFields();
      if (editingColor) {
        await api.put(`/master/colors/${editingColor.id}`, values);
        message.success("수정 완료");
      } else {
        await api.post("/master/colors", values);
        message.success("등록 완료");
      }
      setModalOpen(false);
      form.resetFields();
      setEditingColor(null);
      fetchColors();
    } catch (err: any) {
      if (err?.response?.data?.detail) {
        message.error(err.response.data.detail);
      }
    }
  };

  const handleDelete = async (id: number) => {
    await api.delete(`/master/colors/${id}`);
    message.success("삭제 완료");
    fetchColors();
  };

  const handleUpload = async (file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    try {
      const res = await api.post("/master/colors/upload", formData);
      message.success(`신규 ${res.data.created}건, 수정 ${res.data.updated}건`);
      fetchColors();
    } catch (err: any) {
      console.error("색상 업로드 에러:", err);
      const detail = err?.response?.data?.detail;
      message.error(detail || `엑셀 업로드 실패: ${err?.message || "알 수 없는 오류"}`);
    }
    return false;
  };

  const columns = [
    { title: "색상코드", dataIndex: "color_code", width: 120 },
    { title: "색상명(한)", dataIndex: "color_name_kr", width: 140 },
    { title: "색상명(영)", dataIndex: "color_name_en", width: 140 },
    { title: "마감재코드", dataIndex: "material_code", width: 120 },
    { title: "마감재명(한)", dataIndex: "material_name_kr", width: 140 },
    { title: "마감재명(영)", dataIndex: "material_name_en", width: 140 },
    {
      title: "관리",
      width: 120,
      render: (_: any, record: ColorRecord) => (
        <Space>
          <Button
            size="small"
            icon={<EditOutlined />}
            onClick={() => {
              setEditingColor(record);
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
        색상/마감재 마스터 관리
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
                setEditingColor(null);
                form.resetFields();
                setModalOpen(true);
              }}
            >
              색상 등록
            </Button>
          </Space>
        }
      >
        <Table
          dataSource={colors}
          columns={columns}
          rowKey="id"
          loading={loading}
          scroll={{ x: "max-content" }}
          size="small"
          pagination={{ pageSize: 15 }}
        />
      </Card>

      <Modal
        title={editingColor ? "색상 수정" : "색상 등록"}
        open={modalOpen}
        onOk={handleSave}
        onCancel={() => {
          setModalOpen(false);
          setEditingColor(null);
          form.resetFields();
        }}
        okText="저장"
        cancelText="취소"
      >
        <Form form={form} layout="vertical">
          <Form.Item name="color_code" label="색상코드" rules={[{ required: true, message: "필수" }]}>
            <Input disabled={!!editingColor} />
          </Form.Item>
          <Form.Item name="color_name_kr" label="색상명(한글)" rules={[{ required: true, message: "필수" }]}>
            <Input />
          </Form.Item>
          <Form.Item name="color_name_en" label="색상명(영문)">
            <Input />
          </Form.Item>
          <Form.Item name="material_code" label="마감재코드">
            <Input />
          </Form.Item>
          <Form.Item name="material_name_kr" label="마감재명(한글)">
            <Input />
          </Form.Item>
          <Form.Item name="material_name_en" label="마감재명(영문)">
            <Input />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
