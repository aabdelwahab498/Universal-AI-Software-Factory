using HospitalBackend.Domain.Entities;

namespace HospitalBackend.Application.DTOs;

public record PatientDto(Guid Id, string MedicalRecordNumber, string FirstName, string LastName, DateTime DateOfBirth, string Gender, string Phone, string Email);

public record CreatePatientDto(string FirstName, string LastName, DateTime DateOfBirth, string Gender, string Phone, string Email, string Address);

public record DoctorDto(Guid Id, string Name, string Specialty, string LicenseNumber, string Phone, string Email, Guid DepartmentId);

public record CreateDoctorDto(string Name, string Specialty, string LicenseNumber, string Phone, string Email, Guid DepartmentId);

public record AppointmentDto(Guid Id, Guid PatientId, string PatientName, Guid DoctorId, string DoctorName, DateTime AppointmentDate, AppointmentStatus Status, string Reason);

public record CreateAppointmentDto(Guid PatientId, Guid DoctorId, DateTime AppointmentDate, string Reason);

public record BillDto(Guid Id, Guid PatientId, Guid AppointmentId, decimal Amount, BillStatus Status, DateTime IssueDate, DateTime? PaidDate);

public record CreateBillDto(Guid PatientId, Guid AppointmentId, decimal Amount);
