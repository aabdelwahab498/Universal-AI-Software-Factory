using FluentAssertions;
using HospitalBackend.Application.DTOs;
using HospitalBackend.Application.Services;
using Xunit;

namespace HospitalBackend.UnitTests;

public class HospitalServiceTests
{
    private readonly PatientService _patientService = new();
    private readonly AppointmentService _appointmentService = new();

    [Fact]
    public async Task GetAllAsync_ReturnsInitialPatients()
    {
        var patients = await _patientService.GetAllAsync();
        patients.Should().NotBeNull();
        patients.Should().NotBeEmpty();
    }

    [Fact]
    public async Task CreateAsync_ValidPatient_ReturnsNewPatient()
    {
        var dto = new CreatePatientDto("Jane", "Smith", new DateTime(1990, 1, 1), "Female", "+1-555-0202", "jane@example.com", "456 Oak St");
        var result = await _patientService.CreateAsync(dto);

        result.Should().NotBeNull();
        result.FirstName.Should().Be("Jane");
        result.MedicalRecordNumber.Should().StartWith("MRN-");
    }

    [Fact]
    public async Task AppointmentCreateAsync_ValidAppointment_ReturnsAppointment()
    {
        var dto = new CreateAppointmentDto(Guid.NewGuid(), Guid.NewGuid(), DateTime.UtcNow.AddDays(1), "Routine Checkup");
        var result = await _appointmentService.CreateAsync(dto);

        result.Should().NotBeNull();
        result.Reason.Should().Be("Routine Checkup");
    }
}
