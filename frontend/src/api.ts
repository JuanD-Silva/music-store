// src/api.ts
import type { Track, Customer, PurchaseItem, Employee } from "./types";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "/api";


export async function fetchTracks(search?: string): Promise<Track[]> {
  const params = new URLSearchParams();
  params.set("limit", "50");
  if (search) params.set("search", search);

  const res = await fetch(`${API_BASE_URL}/tracks?${params.toString()}`);
  if (!res.ok) throw new Error("Error fetching tracks");
  return res.json();
}

export interface CreateCustomerPayload {
  first_name: string;
  last_name: string;
  email: string;
  company?: string | null;
  address?: string | null;
  city?: string | null;
  state?: string | null;
  country?: string | null;
  postal_code?: string | null;
  phone?: string | null;
  support_rep_id?: number | null;
}

export async function createCustomer(
  payload: CreateCustomerPayload
): Promise<Customer> {
  const res = await fetch(`${API_BASE_URL}/customers`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Error creating customer");
  return res.json();
}

export async function fetchEmployees(): Promise<Employee[]> {
  const res = await fetch(`${API_BASE_URL}/employees`);
  if (!res.ok) throw new Error("Error fetching employees");
  return res.json();
}

export async function purchaseTracks(
  customerId: number,
  items: PurchaseItem[]
): Promise<Invoice> {
  const res = await fetch(`${API_BASE_URL}/purchase`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ customer_id: customerId, items }),
  });
  if (!res.ok) throw new Error("Error making purchase");
  return res.json();
}

export async function fetchCustomerHistory(customerId: number) {
  const res = await fetch(`${API_BASE_URL}/customers/${customerId}/history`);
  if (!res.ok) throw new Error("Error fetching history");
  return res.json();
}

export interface InvoiceLine {
  track_id: number;
  track_name: string;
  unit_price: number;
  quantity: number;
  line_total: number;
}

export interface EmployeeSummary {
  employee_id: number;
  first_name: string;
  last_name: string;
  title?: string | null;
  reports_to_id?: number | null;
}

export interface Invoice {
  invoice_id: number;
  customer_id: number;
  invoice_date: string;
  total: number;
  employee: EmployeeSummary | null;
  lines: InvoiceLine[];
}
