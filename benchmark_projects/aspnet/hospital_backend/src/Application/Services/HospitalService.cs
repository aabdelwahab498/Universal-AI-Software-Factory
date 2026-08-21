using HospitalBackend.Application.DTOs;
using HospitalBackend.Domain.Entities;

namespace HospitalBackend.Application.Services;

public interface IPatientService
{
    Task<IReadOnlyList<PatientDto>> GetAllAsync();
    Task<PatientDto> CreateAsync(CreatePatientDto dto);
}

public interface IAppointmentService
{
    Task<IReadOnlyList<AppointmentDto>> GetAllAsync();
    Task<AppointmentDto> CreateAsync(CreateAppointmentDto dto);
}

public class PatientService : IPatientService
{
    private static readonly List<PatientDto> _patients = new()
    {
        new(Guid.NewGuid(), "MRN-001", "John", "Doe", new DateTime(1985, 5, 12), "Male", "+1-555-0101", "john.doe@example.com")
    };

    public Task<IReadOnlyList<PatientDto>> GetAllAsync() => Task.FromResult<IReadOnlyList<PatientDto>>(_patients);

    public Task<PatientDto> CreateAsync(CreatePatientDto dto)
    {
        var mrn = $"MRN-{DateTime.UtcNow.Ticks.ToString()[..6]}";
        var patient = new PatientDto(Guid.NewGuid(), mrn, dto.FirstName, dto.LastName, dto.DateOfBirth, dto.Gender, dto.Phone, dto.Email);
        _patients.Add(patient);
        return Task.FromResult(patient);
    }
}

public class AppointmentService : IAppointmentService
{
    private static readonly List<AppointmentDto> _appointments = new();

    public Task<IReadOnlyList<AppointmentDto>> GetAllAsync() => Task.FromResult<IReadOnlyList<AppointmentDto>>(_appointments);

    public Task<AppointmentDto> CreateAsync(CreateAppointmentDto dto)
    {
        var appt = new AppointmentDto(Guid.NewGuid(), dto.PatientId, "John Doe", dto.DoctorId, "Dr. Smith", dto.AppointmentDate, AppointmentStatus.Scheduled, dto.Reason);
        _appointments.Add(appt);
        return Task.FromResult(appt);
    }
}
