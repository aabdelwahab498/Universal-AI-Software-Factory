using System.Linq.Expressions;
using FluentAssertions;
using InventoryBackend.Application.DTOs;
using InventoryBackend.Application.Exceptions;
using InventoryBackend.Application.Interfaces;
using InventoryBackend.Domain.Entities;
using InventoryBackend.Domain.Interfaces;
using InventoryBackend.Infrastructure.Services;
using Moq;
using Xunit;

namespace InventoryBackend.UnitTests;

public class CategoryServiceTests
{
    private readonly Mock<IUnitOfWork> _unitOfWorkMock;
    private readonly Mock<IRepository<Category>> _categoryRepoMock;
    private readonly Mock<IAuditLogService> _auditLogServiceMock;
    private readonly CategoryService _categoryService;

    public CategoryServiceTests()
    {
        _unitOfWorkMock = new Mock<IUnitOfWork>();
        _categoryRepoMock = new Mock<IRepository<Category>>();
        _auditLogServiceMock = new Mock<IAuditLogService>();

        _unitOfWorkMock.Setup(u => u.Repository<Category>()).Returns(_categoryRepoMock.Object);

        _categoryService = new CategoryService(_unitOfWorkMock.Object, _auditLogServiceMock.Object);
    }

    [Fact]
    public async Task CreateAsync_NewCategory_ReturnsCategoryDto()
    {
        // Arrange
        var request = new CreateCategoryDto("Hardware", "Hardware components");
        _categoryRepoMock.Setup(r => r.ExistsAsync(It.IsAny<Expression<Func<Category, bool>>>(), It.IsAny<CancellationToken>()))
            .ReturnsAsync(false);

        // Act
        var result = await _categoryService.CreateAsync(request);

        // Assert
        result.Should().NotBeNull();
        result.Name.Should().Be("Hardware");
        _categoryRepoMock.Verify(r => r.AddAsync(It.IsAny<Category>(), It.IsAny<CancellationToken>()), Times.Once);
        _unitOfWorkMock.Verify(u => u.SaveChangesAsync(It.IsAny<CancellationToken>()), Times.Once);
    }

    [Fact]
    public async Task CreateAsync_DuplicateCategory_ThrowsConflictException()
    {
        // Arrange
        var request = new CreateCategoryDto("Hardware", "Hardware components");
        _categoryRepoMock.Setup(r => r.ExistsAsync(It.IsAny<Expression<Func<Category, bool>>>(), It.IsAny<CancellationToken>()))
            .ReturnsAsync(true);

        // Act
        Func<Task> act = async () => await _categoryService.CreateAsync(request);

        // Assert
        await act.Should().ThrowAsync<ConflictException>();
    }

    [Fact]
    public async Task GetByIdAsync_NonExistent_ThrowsNotFoundException()
    {
        // Arrange
        var id = Guid.NewGuid();
        _categoryRepoMock.Setup(r => r.GetByIdAsync(id, It.IsAny<CancellationToken>()))
            .ReturnsAsync((Category?)null);

        // Act
        Func<Task> act = async () => await _categoryService.GetByIdAsync(id);

        // Assert
        await act.Should().ThrowAsync<NotFoundException>();
    }
}
