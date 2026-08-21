using FluentAssertions;
using InventoryBackend.Application.DTOs;
using InventoryBackend.Application.Exceptions;
using InventoryBackend.Application.Interfaces;
using InventoryBackend.Domain.Entities;
using InventoryBackend.Domain.Enums;
using InventoryBackend.Domain.Interfaces;
using InventoryBackend.Infrastructure.Identity;
using InventoryBackend.Infrastructure.Security;
using InventoryBackend.Infrastructure.Services;
using Microsoft.AspNetCore.Identity;
using Moq;
using Xunit;

namespace InventoryBackend.UnitTests;

public class AuthServiceTests
{
    private readonly Mock<UserManager<ApplicationUser>> _userManagerMock;
    private readonly Mock<RoleManager<ApplicationRole>> _roleManagerMock;
    private readonly Mock<IJwtTokenGenerator> _jwtGeneratorMock;
    private readonly Mock<IUnitOfWork> _unitOfWorkMock;
    private readonly Mock<IRepository<RefreshToken>> _refreshTokenRepoMock;
    private readonly Mock<ICurrentUserService> _currentUserServiceMock;
    private readonly Mock<IAuditLogService> _auditLogServiceMock;
    private readonly AuthService _authService;

    public AuthServiceTests()
    {
        var userStoreMock = new Mock<IUserStore<ApplicationUser>>();
        _userManagerMock = new Mock<UserManager<ApplicationUser>>(userStoreMock.Object, null!, null!, null!, null!, null!, null!, null!, null!);

        var roleStoreMock = new Mock<IRoleStore<ApplicationRole>>();
        _roleManagerMock = new Mock<RoleManager<ApplicationRole>>(roleStoreMock.Object, null!, null!, null!, null!);

        _jwtGeneratorMock = new Mock<IJwtTokenGenerator>();
        _unitOfWorkMock = new Mock<IUnitOfWork>();
        _refreshTokenRepoMock = new Mock<IRepository<RefreshToken>>();
        _currentUserServiceMock = new Mock<ICurrentUserService>();
        _auditLogServiceMock = new Mock<IAuditLogService>();

        _unitOfWorkMock.Setup(u => u.Repository<RefreshToken>()).Returns(_refreshTokenRepoMock.Object);

        _authService = new AuthService(
            _userManagerMock.Object,
            _roleManagerMock.Object,
            _jwtGeneratorMock.Object,
            _unitOfWorkMock.Object,
            _currentUserServiceMock.Object,
            _auditLogServiceMock.Object
        );
    }

    [Fact]
    public async Task LoginAsync_ValidCredentials_ReturnsTokenResponse()
    {
        // Arrange
        var request = new LoginRequestDto("test@example.com", "Password123!");
        var user = new ApplicationUser { Id = "user-1", Email = request.Email, FirstName = "Test", LastName = "User", IsActive = true };

        _userManagerMock.Setup(u => u.FindByEmailAsync(request.Email)).ReturnsAsync(user);
        _userManagerMock.Setup(u => u.CheckPasswordAsync(user, request.Password)).ReturnsAsync(true);
        _userManagerMock.Setup(u => u.GetRolesAsync(user)).ReturnsAsync(new List<string> { "User" });

        _jwtGeneratorMock.Setup(j => j.GenerateAccessToken(user, It.IsAny<IList<string>>()))
            .Returns(("access_token_123", DateTime.UtcNow.AddHours(1)));
        _jwtGeneratorMock.Setup(j => j.GenerateRefreshToken()).Returns("refresh_token_123");

        // Act
        var result = await _authService.LoginAsync(request);

        // Assert
        result.Should().NotBeNull();
        result.AccessToken.Should().Be("access_token_123");
        result.RefreshToken.Should().Be("refresh_token_123");
        result.User.Email.Should().Be(request.Email);
    }

    [Fact]
    public async Task LoginAsync_InvalidPassword_ThrowsUnauthorizedException()
    {
        // Arrange
        var request = new LoginRequestDto("test@example.com", "WrongPassword");
        var user = new ApplicationUser { Id = "user-1", Email = request.Email, IsActive = true };

        _userManagerMock.Setup(u => u.FindByEmailAsync(request.Email)).ReturnsAsync(user);
        _userManagerMock.Setup(u => u.CheckPasswordAsync(user, request.Password)).ReturnsAsync(false);

        // Act
        Func<Task> act = async () => await _authService.LoginAsync(request);

        // Assert
        await act.Should().ThrowAsync<UnauthorizedException>();
    }
}
