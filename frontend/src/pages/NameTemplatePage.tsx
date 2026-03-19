import { useEffect, useState } from "react";
import {
  Card,
  Table,
  Button,
  Modal,
  Form,
  Input,
  Select,
  Space,
  message,
  Popconfirm,
  Typography,
  Tag,
  Divider,
} from "antd";
import {
  PlusOutlined,
  EditOutlined,
  DeleteOutlined,
  MinusCircleOutlined,
} from "@ant-design/icons";
import api from "../api/client";

const { Title, Text } = Typography;

interface TemplateBlock {
  type: string;
  value: string;
}

interface NameTemplateRecord {
  id: number;
  template_name: string;
  template_pattern: TemplateBlock[];
  target_column: string;
}

const AVAILABLE_FIELDS = [
  { value: "item_code", label: "품목코드" },
  { value: "item_name_kr", label: "단품명(한)" },
  { value: "item_name_en", label: "단품명(영)" },
  { value: "series_code", label: "시리즈코드" },
  { value: "series_name_kr", label: "시리즈명(한)" },
  { value: "series_name_en", label: "시리즈명(영)" },
  { value: "item_group", label: "품목그룹" },
  { value: "color_code", label: "색상코드" },
  { value: "color_name_kr", label: "색상명(한)" },
  { value: "color_name_en", label: "색상명(영)" },
  { value: "material_code", label: "마감재코드" },
  { value: "material_name_kr", label: "마감재명(한)" },
  { value: "material_name_en", label: "마감재명(영)" },
];

export default function NameTemplatePage() {
  const [templates, setTemplates] = useState<NameTemplateRecord[]>([]);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingTmpl, setEditingTmpl] = useState<NameTemplateRecord | null>(null);
  const [form] = Form.useForm();

  const fetchTemplates = () => {
    setLoading(true);
    api
      .get("/rules/templates")
      .then((res) => setTemplates(res.data))
      .catch(() => message.error("템플릿 조회 실패"))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchTemplates();
  }, []);

  const handleSave = async () => {
    try {
      const values = await form.validateFields();
      if (editingTmpl) {
        await api.put(`/rules/templates/${editingTmpl.id}`, values);
        message.success("수정 완료");
      } else {
        await api.post("/rules/templates", values);
        message.success("등록 완료");
      }
      setModalOpen(false);
      form.resetFields();
      setEditingTmpl(null);
      fetchTemplates();
    } catch (err: any) {
      if (err?.response?.data?.detail) {
        message.error(err.response.data.detail);
      }
    }
  };

  const handleDelete = async (id: number) => {
    await api.delete(`/rules/templates/${id}`);
    message.success("삭제 완료");
    fetchTemplates();
  };

  // 패턴 미리보기 텍스트 생성
  const previewPattern = (pattern: TemplateBlock[]) =>
    pattern
      .map((b) =>
        b.type === "field"
          ? `[${AVAILABLE_FIELDS.find((f) => f.value === b.value)?.label || b.value}]`
          : b.value
      )
      .join("");

  const columns = [
    { title: "템플릿명", dataIndex: "template_name", width: 160 },
    { title: "대상 컬럼", dataIndex: "target_column", width: 140 },
    {
      title: "조합 공식",
      render: (_: any, record: NameTemplateRecord) => (
        <Text code>{previewPattern(record.template_pattern)}</Text>
      ),
    },
    {
      title: "블록 수",
      width: 80,
      render: (_: any, record: NameTemplateRecord) => (
        <Tag>{record.template_pattern.length}개</Tag>
      ),
    },
    {
      title: "관리",
      width: 120,
      render: (_: any, record: NameTemplateRecord) => (
        <Space>
          <Button
            size="small"
            icon={<EditOutlined />}
            onClick={() => {
              setEditingTmpl(record);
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
        명칭 자동 조합 빌더
      </Title>
      <Card
        extra={
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={() => {
              setEditingTmpl(null);
              form.resetFields();
              setModalOpen(true);
            }}
          >
            템플릿 추가
          </Button>
        }
      >
        <Table
          dataSource={templates}
          columns={columns}
          rowKey="id"
          loading={loading}
          size="small"
          pagination={{ pageSize: 10 }}
        />
      </Card>

      <Modal
        title={editingTmpl ? "템플릿 수정" : "템플릿 추가"}
        open={modalOpen}
        onOk={handleSave}
        onCancel={() => {
          setModalOpen(false);
          setEditingTmpl(null);
          form.resetFields();
        }}
        okText="저장"
        cancelText="취소"
        width={650}
      >
        <Form form={form} layout="vertical" initialValues={{ template_pattern: [] }}>
          <Form.Item name="template_name" label="템플릿명" rules={[{ required: true, message: "필수" }]}>
            <Input placeholder="예: 단품명칭(한)" />
          </Form.Item>
          <Form.Item name="target_column" label="대상 ERP 컬럼" rules={[{ required: true, message: "필수" }]}>
            <Input placeholder="이 템플릿이 값을 넣을 ERP 컬럼명" />
          </Form.Item>

          <Divider>조합 블록 (순서대로 연결됩니다)</Divider>
          <Text type="secondary" style={{ display: "block", marginBottom: 12 }}>
            예: [시리즈명(한)] + " " + [단품명(한)] + " _ " + [마감재명(한)] + " ㅣ " + [색상명(한)]
          </Text>

          <Form.List name="template_pattern">
            {(fields, { add, remove }) => (
              <>
                {fields.map(({ key, name, ...rest }) => (
                  <Space key={key} align="start" style={{ display: "flex", marginBottom: 8 }}>
                    <Form.Item {...rest} name={[name, "type"]} rules={[{ required: true }]}>
                      <Select
                        style={{ width: 120 }}
                        options={[
                          { value: "field", label: "필드 참조" },
                          { value: "text", label: "직접 입력" },
                        ]}
                        placeholder="타입"
                      />
                    </Form.Item>
                    <Form.Item noStyle shouldUpdate={(prev, cur) => {
                      const prevType = prev.template_pattern?.[name]?.type;
                      const curType = cur.template_pattern?.[name]?.type;
                      return prevType !== curType;
                    }}>
                      {() => {
                        const blocks = form.getFieldValue("template_pattern") || [];
                        const currentType = blocks[name]?.type;
                        return (
                          <Form.Item {...rest} name={[name, "value"]} rules={[{ required: true }]}>
                            {currentType === "field" ? (
                              <Select
                                style={{ width: 180 }}
                                options={AVAILABLE_FIELDS}
                                placeholder="필드 선택"
                              />
                            ) : (
                              <Input style={{ width: 180 }} placeholder='예: " _ "' />
                            )}
                          </Form.Item>
                        );
                      }}
                    </Form.Item>
                    <MinusCircleOutlined onClick={() => remove(name)} style={{ marginTop: 8 }} />
                  </Space>
                ))}
                <Button type="dashed" onClick={() => add()} block icon={<PlusOutlined />}>
                  블록 추가
                </Button>
              </>
            )}
          </Form.List>
        </Form>
      </Modal>
    </div>
  );
}
