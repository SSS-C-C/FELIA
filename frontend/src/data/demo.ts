export type DemoEvaluation = {
  id: string; date: string; establishment: string; area: string; location: string;
  surface: string; operator: string; fr: number; status: string; config: string;
};

export const demoEvaluations: DemoEvaluation[] = [
  { id: "EV-2026-0008", date: "18/09/2026 09:42", establishment: "Hospital demostrativo", area: "UCI", location: "Box 03", surface: "Baranda de cama", operator: "Operador demo", fr: 18.4, status: "Procesada", config: "DEV-003" },
  { id: "EV-2026-0007", date: "17/09/2026 15:18", establishment: "Hospital demostrativo", area: "Emergencias", location: "Cubículo 02", surface: "Mesa auxiliar", operator: "Operador demo", fr: 31.7, status: "Procesada", config: "DEV-003" },
  { id: "EV-2026-0006", date: "17/09/2026 11:06", establishment: "Hospital demostrativo", area: "Hospitalización", location: "Habitación 12", surface: "Manija", operator: "Operador demo", fr: 9.8, status: "Procesada", config: "DEV-002" },
  { id: "EV-2026-0005", date: "16/09/2026 16:31", establishment: "Hospital demostrativo", area: "Quirófano", location: "Sala 01", surface: "Mesa de apoyo", operator: "Operador demo", fr: 24.2, status: "Procesada", config: "DEV-002" },
  { id: "EV-2026-0004", date: "16/09/2026 10:15", establishment: "Hospital demostrativo", area: "Consulta externa", location: "Consultorio 04", surface: "Camilla", operator: "Operador demo", fr: 14.6, status: "Procesada", config: "DEV-001" },
];

export const demoReports = [
  { id: "REP-2026-0003", evaluation: "EV-2026-0008", date: "18/09/2026 09:50", title: "Reporte de evaluación de fluorescencia residual en superficie" },
  { id: "REP-2026-0002", evaluation: "EV-2026-0007", date: "17/09/2026 15:24", title: "Reporte de evaluación de fluorescencia residual en superficie" },
  { id: "REP-2026-0001", evaluation: "EV-2026-0006", date: "17/09/2026 11:12", title: "Reporte de evaluación de fluorescencia residual en superficie" },
];
