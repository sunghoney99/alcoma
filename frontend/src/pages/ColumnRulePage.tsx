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
  InputNumber,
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

const { Title } = Typography;

interface ConditionItem {
  field: string;
  operator: string;
  value: string;
  result: string;
}

interface ColumnRuleRecord {
  id: number;
  column_name: string;
  display_order: number;
  rule_type: string;
  fixed_value: string;
  conditions: ConditionItem[];
}

const RULE_TYPE_LABELS: Record<string, { label: string; color: string }> = {
  blank: { label: "공란 유지", color: "default" },
  fixed: { label: "단일 고정값", color: "blue" },
  conditional: { label: "조건부 추출", color: "purple" },
};

const OPERATORS = [
  { value: "starts_with", label: "~로 시작" },
  { value: "ends_with", label: "~로 끝남" },
  { value: "contains", label: "~를 포함" },
  { value: "equals", label: "일치" },
  { value: "not_equals", label: "불일치" },
];

const FIELDS = [
  { value: "item_code", label: "품목코드" },
  { value: "color_code", label: "색상코드" },
  { value: "series_code", label: "시리즈코드" },
  { value: "item_group", label: "품목그룹" },
  { value: "material_code", label: "마감재코드" },
];

export default function ColumnRulePage() {
  const [rules, setRules] = useState<ColumnRuleRecord[]>([]);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingRule, setEditingRule] = useState<ColumnRuleRecord | null>(null);
  const [form] = Form.useForm();
  const ruleType = Form.useWatch("rule_type", form);

  const fetchRules = () => {
    setLoading(true);
    api
      .get("/rules/columns")
      .then((res) => setRules(res.data))
      .catch(() => message.error("컬럼 룰 조회 실패"))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchRules();
  }, []);

  const handleSave = async () => {
    try {
      const values = await form.validateFields();
      const payload = {
        ...values,
        conditions: values.conditions || [],
      };
      if (editingRule) {
        await api.put(`/rules/columns/${editingRule.id}`, payload);
        message.success("수정 완료");
      } else {
        await api.post("/rules/columns", payload);
        message.success("등록 완료");
      }
      setModalOpen(false);
      form.resetFields();
      setEditingRule(null);
      fetchRules();
    } catch (err: any) {
      if (err?.response?.data?.detail) {
        message.error(err.response.data.detail);
      }
    }
  };

  const handleDelete = async (id: number) => {
    await api.delete(`/rules/columns/${id}`);
    message.success("삭제 완료");
    fetchRules();
  };

  const columns = [
    { title: "순서", dataIndex: "display_order", width: 60, sorter: (a: ColumnRuleRecord, b: ColumnRuleRecord) => a.display_order - b.display_order },
    { title: "ERP 컬럼명", dataIndex: "column_name", width: 180 },
    {
      title: "룰 타입",
      dataIndex: "rule_type",
      width: 120,
      render: (type: string) => {
        const config = RULE_TYPE_LABELS[type] || { label: type, color: "default" };
        return <Tag color={config.color}>{config.label}</Tag>;
      },
    },
    {
      title: "설정값",
      width: 200,
      render: (_: any, record: ColumnRuleRecord) => {
        if (record.rule_type === "blank") return <Tag>빈칸</Tag>;
        if (record.rule_type === "fixed") return <Tag color="blue">{record.fixed_value}</Tag>;
        if (record.rule_type === "conditional")
          return <Tag color="purple">{record.conditions.length}개 조건</Tag>;
        return "-";
      },
    },
    {
      title: "관리",
      width: 120,
      render: (_: any, record: ColumnRuleRecord) => (
        <Space>
          <Button
            size="small"
            icon={<EditOutlined />}
            onClick={() => {
              setEditingRule(record);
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
        컬럼별 추출 타입 설정
      </Title>
      <Card
        extra={
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={() => {
              setEditingRule(null);
              form.resetFields();
              setModalOpen(true);
            }}
          >
            컬럼 룰 추가
          </Button>
        }
      >
        <Table
          dataSource={rules}
          columns={columns}
          rowKey="id"
          loading={loading}
          size="small"
          pagination={{ pageSize: 20 }}
        />
      </Card>

      <Modal
        title={editingRule ? "컬럼 룰 수정" : "컬럼 룰 추가"}
        open={modalOpen}
        onOk={handleSave}
        onCancel={() => {
          setModalOpen(false);
          setEditingRule(null);
          form.resetFields();
        }}
        okText="저장"
        cancelText="취소"
        width={700}
      >
        <Form form={form} layout="vertical" initialValues={{ rule_type: "blank", display_order: 0, conditions: [] }}>
          <Form.Item name="column_name" label="ERP 컬럼명" rules={[{ required: true, message: "필수" }]}>
            <Input placeholder="예: 브랜드구분" />
          </Form.Item>
          <Form.Item name="display_order" label="정렬 순서">
            <InputNumber min={0} />
          </Form.Item>
          <Form.Item name="rule_type" label="룰 타입" rules={[{ required: true }]}>
            <Select
              options={[
                { value: "blank", label: "① 공란 유지 - 항상 빈칸" },
                { value: "fixed", label: "② 단일 고정값 - 전 제품 공통 코드" },
                { value: "conditional", label: "③ 조건부 추출 - If-Then 룰" },
              ]}
            />
          </Form.Item>

          {ruleType === "fixed" && (
            <Form.Item name="fixed_value" label="고정값" rules={[{ required: true, message: "필수" }]}>
              <Input placeholder="예: T60P02" />
            </Form.Item>
          )}

          {ruleType === "conditional" && (
            <>
              <Divider>조건 룰 (If-Then)</Divider>
              <Form.List name="conditions">
                {(fields, { add, remove }) => (
                  <>
                    {fields.map(({ key, name, ...rest }) => (
                      <Space key={key} align="start" style={{ display: "flex", marginBottom: 8 }}>
                        <Form.Item {...rest} name={[name, "field"]} rules={[{ required: true }]}>
                          <Select style={{ width: 110 }} options={FIELDS} placeholder="필드" />
                        </Form.Item>
                        <Form.Item {...rest} name={[name, "operator"]} rules={[{ required: true }]}>
                          <Select style={{ width: 100 }} options={OPERATORS} placeholder="조건" />
                        </Form.Item>
                        <Form.Item {...rest} name={[name, "value"]} rules={[{ required: true }]}>
                          <Input style={{ width: 100 }} placeholder="비교값" />
                        </Form.Item>
                        <Form.Item {...rest} name={[name, "result"]} rules={[{ required: true }]}>
                          <Input style={{ width: 120 }} placeholder="결과값" />
                        </Form.Item>
                        <MinusCircleOutlined onClick={() => remove(name)} style={{ marginTop: 8 }} />
                      </Space>
                    ))}
                    <Button type="dashed" onClick={() => add()} block icon={<PlusOutlined />}>
                      조건 추가
                    </Button>
                  </>
                )}
              </Form.List>
            </>
          )}
        </Form>
      </Modal>
    </div>
  );
}
