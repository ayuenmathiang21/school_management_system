import { apiClient } from "../axios";
import { createCrudService } from "../crud";
import { actionPath, endpoints } from "../endpoints";
import type { QueryParams } from "../../types/api";

export const feeCategoryApi = createCrudService(endpoints.fees.categories);
export const paymentMethodApi = createCrudService(endpoints.fees.paymentMethods);
export const feeStructureApi = createCrudService(endpoints.fees.structures);
export const discountApi = createCrudService(endpoints.fees.discounts);
export const scholarshipApi = createCrudService(endpoints.fees.scholarships);
export const feeWaiverApi = createCrudService(endpoints.fees.waivers);
export const studentFeeApi = createCrudService(endpoints.fees.studentFees);
export const invoiceApi = createCrudService(endpoints.fees.invoices);
export const invoiceItemApi = createCrudService(endpoints.fees.invoiceItems);
export const paymentApi = createCrudService(endpoints.fees.payments);
export const receiptApi = createCrudService(endpoints.fees.receipts);
export const fineApi = createCrudService(endpoints.fees.fines);
export const studentBalanceApi = createCrudService(endpoints.fees.balances);

export const feeActionsApi = {
  async invoiceItems(id: number | string) { return (await apiClient.get(actionPath(endpoints.fees.invoices, id, "items"))).data; },
  async checkOverdue(id: number | string) { return (await apiClient.post(actionPath(endpoints.fees.invoices, id, "check_overdue"))).data; },
  async invoicePayments(id: number | string) { return (await apiClient.get(actionPath(endpoints.fees.invoices, id, "payments"))).data; },
  async studentPayments(studentId: number | string) { return (await apiClient.get(`${endpoints.fees.payments}student/${encodeURIComponent(String(studentId))}/`)).data; },
  async paymentReceipt(id: number | string) { return (await apiClient.get(actionPath(endpoints.fees.payments, id, "receipt"))).data; },
  async studentReceipts(studentId: number | string) { return (await apiClient.get(`${endpoints.fees.receipts}student/${encodeURIComponent(String(studentId))}/`)).data; },
  async balanceDashboard(params?: QueryParams) { return (await apiClient.get(`${endpoints.fees.balances}dashboard/`, { params })).data; },
  async outstandingBalances(params?: QueryParams) { return (await apiClient.get(`${endpoints.fees.balances}outstanding/`, { params })).data; },
  async recalculateBalance(id: number | string) { return (await apiClient.post(actionPath(endpoints.fees.balances, id, "recalculate"))).data; },
  async bulkRecalculateBalances() { return (await apiClient.post(`${endpoints.fees.administration}bulk_recalculate_balances/`)).data; },
  async checkOverdueInvoices() { return (await apiClient.post(`${endpoints.fees.administration}check_overdue_invoices/`)).data; },
  async revenueSummary(params?: QueryParams) { return (await apiClient.get(`${endpoints.fees.administration}revenue_summary/`, { params })).data; },
  async paymentSummary(params?: QueryParams) { return (await apiClient.get(`${endpoints.fees.administration}payment_summary/`, { params })).data; },
  async outstandingStudents(params?: QueryParams) { return (await apiClient.get(`${endpoints.fees.administration}outstanding_students/`, { params })).data; },
  async overdueInvoices(params?: QueryParams) { return (await apiClient.get(`${endpoints.fees.administration}overdue_invoices/`, { params })).data; },
};
