import { useState } from "react";
import {
  Card,
  Upload,
  Button,
  Table,
  Tag,
  Typography,
  Transfer,
  message,
  Space,
  Alert,
  Tooltip,
} from "antd";
import {
  InboxOutlined,
  DownloadOutlined,
  SwapOutlined,
} from "@ant-design/icons";
import type { UploadFile as AntUploadFile } from "antd";
import api from "../api/client";

const { Dragger } = Upload;
const { Title, Text } = Typography;

interface ProcessedRow {
  row_index: number;
  data: Record<string, string>;
  errors: string[];
  truncated: string[];
}

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null);
  const [results, setResults] = useState<ProcessedRow[]>([]);
  const [allColumns, setAllColumns] = useState<string[]>([]);
  const [selectedColumns, setSelectedColumns] = useState<string[]>([]);
  const [step, setStep] = useState<"upload" | "preview" | "select">("upload");
  const [loading, setLoading] = useState(false);

  // 1단계: 엑셀 업로드 및 처리
  const handleProcess = async () => {
    if (!file) return;
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append("file", file);
      const res = await api.post("/engine/process", formData);
      const data: ProcessedRow[] = res.data;
      setResults(data);

      // 컬럼 목록 추출
      if (data.length > 0) {
        const cols = Object.keys(data[0].data);
        setAllColumns(cols);
        setSelectedColumns(cols); // 기본: 전체 선택
      }
      setStep("preview");
      message.success(`${data.length}건 처리 완료`);
    } catch (err: any) {
      console.error("업로드 에러:", err);
      const detail = err?.response?.data?.detail;
      if (detail) {
        message.error(detail);
      } else if (err?.message) {
        message.error(`오류: ${err.message}`);
      } else {
        message.error("처리 중 오류 발생. 백엔드 서버(8000)가 실행 중인지 확인해주세요.");
      }
    } finally {
      setLoading(false);
    }
  };

  // 3단계: 다운로드
  const handleDownload = async () => {
    if (!file || selectedColumns.length === 0) {
      message.warning("다운로드할 컬럼을 선택해주세요.");
      return;
    }
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append("file", file);
      formData.append("selected_columns", selectedColumns.join(","));

      const res = await api.post("/engine/download", formData, {
        responseType: "blob",
      });

      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement("a");
      link.href = url;
      link.download = "alcoma_erp_export.xlsx";
      link.click();
      window.URL.revokeObjectURL(url);
      message.success("다운로드 완료!");
    } catch (err: any) {
      message.error("다운로드 중 오류 발생");
    } finally {
      setLoading(false);
    }
  };

  // 에러 카운트
  const errorCount = results.filter((r) => r.errors.length > 0).length;

  // 테이블 컬럼 생성
  const tableColumns = [
    {
      title: "#",
      dataIndex: "row_index",
      width: 50,
      render: (v: number) => v + 1,
    },
    ...allColumns.slice(0, 10).map((col) => ({
      title: col,
      dataIndex: ["data", col],
      ellipsis: true,
      width: 120,
      render: (_: any, record: ProcessedRow) => {
        const val = record.data[col];
        const hasError = record.errors.length > 0 && val === "";
        const isTruncated = record.truncated.includes(col);
        return (
          <Tooltip title={isTruncated ? "50자 절삭됨" : hasError ? "조건 룰 없음" : ""}>
            <span
              style={{
                background: hasError
                  ? "#FFB3B3"
                  : isTruncated
                  ? "#B3D9FF"
                  : "transparent",
                padding: "2px 4px",
                borderRadius: 4,
              }}
            >
              {val || (hasError ? "⚠" : "")}
            </span>
          </Tooltip>
        );
      },
    })),
    {
      title: "상태",
      width: 120,
      render: (_: any, record: ProcessedRow) =>
        record.errors.length > 0 ? (
          <Tooltip title={record.errors.join("\n")}>
            <Tag color="red">오류 {record.errors.length}건</Tag>
          </Tooltip>
        ) : (
          <Tag color="green">정상</Tag>
        ),
    },
  ];

  return (
    <div>
      <Title level={3} style={{ marginBottom: 24 }}>
        코드 변환
      </Title>

      {/* 1단계: 업로드 */}
      {step === "upload" && (
        <Card>
          <Dragger
            accept=".xlsx,.xls"
            maxCount={1}
            beforeUpload={(f) => {
              setFile(f);
              return false; // 자동 업로드 방지
            }}
            onRemove={() => setFile(null)}
          >
            <p className="ant-upload-drag-icon">
              <InboxOutlined style={{ fontSize: 48, color: "#1677ff" }} />
            </p>
            <p style={{ fontSize: 16, fontWeight: 500 }}>
              엑셀 파일을 이곳에 끌어다 놓으세요
            </p>
            <p style={{ color: "#999" }}>
              열 1: 품목코드 / 열 2: 색상코드 (필수)
            </p>
          </Dragger>
          <div style={{ textAlign: "center", marginTop: 24 }}>
            <Button
              type="primary"
              size="large"
              disabled={!file}
              loading={loading}
              onClick={handleProcess}
            >
              변환 시작
            </Button>
          </div>
        </Card>
      )}

      {/* 2단계: 미리보기 */}
      {step === "preview" && (
        <div>
          {errorCount > 0 && (
            <Alert
              message={`${errorCount}건의 행에서 매칭 오류가 발생했습니다. (붉은색 = 조건 룰 없음)`}
              type="warning"
              showIcon
              style={{ marginBottom: 16 }}
            />
          )}
          <Card
            title={`처리 결과 (${results.length}건)`}
            extra={
              <Space>
                <Button onClick={() => { setStep("upload"); setResults([]); }}>
                  다시 업로드
                </Button>
                <Button
                  type="primary"
                  icon={<SwapOutlined />}
                  onClick={() => setStep("select")}
                >
                  컬럼 선택 & 다운로드
                </Button>
              </Space>
            }
          >
            <Text type="secondary" style={{ marginBottom: 8, display: "block" }}>
              * 처음 10개 컬럼만 미리보기 표시됩니다
            </Text>
            <Table
              dataSource={results}
              columns={tableColumns}
              rowKey="row_index"
              scroll={{ x: "max-content" }}
              size="small"
              pagination={{ pageSize: 20 }}
            />
          </Card>
        </div>
      )}

      {/* 3단계: 듀얼 리스트 컬럼 선택 (F-6) */}
      {step === "select" && (
        <Card
          title="다운로드 컬럼 선택 및 순서 설정"
          extra={
            <Space>
              <Button onClick={() => setStep("preview")}>뒤로</Button>
              <Button
                type="primary"
                icon={<DownloadOutlined />}
                loading={loading}
                onClick={handleDownload}
              >
                ERP 엑셀 다운로드
              </Button>
            </Space>
          }
        >
          <Alert
            message="좌측에서 필요한 컬럼을 선택하여 우측으로 옮기세요. 우측 목록 순서가 엑셀 열 순서입니다."
            type="info"
            showIcon
            style={{ marginBottom: 16 }}
          />
          <Transfer
            dataSource={allColumns.map((col) => ({
              key: col,
              title: col,
            }))}
            titles={["전체 컬럼", "내보낼 컬럼 (순서)"]}
            targetKeys={selectedColumns}
            onChange={(nextTargetKeys) =>
              setSelectedColumns(nextTargetKeys as string[])
            }
            render={(item) => item.title || ""}
            listStyle={{ width: 350, height: 400 }}
            showSearch
            filterOption={(input, option) =>
              (option?.title || "").toLowerCase().includes(input.toLowerCase())
            }
          />
        </Card>
      )}
    </div>
  );
}
