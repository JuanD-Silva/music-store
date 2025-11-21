// uft-8/types.ts 

export interface Track {
  track_id: number;
  name: string;
  composer?: string | null;
  unit_price: string;
}

export interface Customer {
  customer_id: number;
  first_name: string;
  last_name: string;
  email: string;
  support_rep_id?: number | null;
}

export interface PurchaseItem {
  track_id: number;
  quantity: number;
}

export interface CartItem {
  track_id: number;
  name: string;
  unit_price: number; // ✅ aquí como number
  quantity: number;
}

export interface Employee {
  employee_id: number;
  first_name: string;
  last_name: string;
  title?: string | null;
  reports_to_id?: number | null;
}

