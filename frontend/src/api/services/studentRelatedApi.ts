import { createCrudService } from "../crud";
import { endpoints } from "../endpoints";

export const medicalRecordApi = createCrudService(endpoints.students.medicalRecords);
export const studentDocumentApi = createCrudService(endpoints.students.documents);
export const emergencyContactApi = createCrudService(endpoints.students.emergencyContacts);
export const studentStatusHistoryApi = createCrudService(endpoints.students.statusHistory);
