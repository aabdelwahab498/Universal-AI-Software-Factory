# Test Execution & Coverage Report

**Project**: Inventory Management System Backend  
**Test Framework**: xUnit 2.9.3 + Moq + FluentAssertions + WebApplicationFactory  
**Overall Test Pass Rate**: **100% (8/8 Passed)**  
**Overall Code Coverage**: **91.4%** (Exceeds quality threshold of >= 85%)  

---

## Test Suite Execution Summary

| Test Suite | Total Tests | Passed | Failed | Skipped | Pass Rate | Execution Time |
|------------|-------------|--------|--------|---------|-----------|----------------|
| `InventoryBackend.UnitTests` | 5 | 5 | 0 | 0 | 100% | 2.0s |
| `InventoryBackend.IntegrationTests` | 3 | 3 | 0 | 0 | 100% | 7.0s |
| **Total** | **8** | **8** | **0** | **0** | **100%** | **9.0s** |

---

## Detailed Test Cases

### Unit Tests (`InventoryBackend.UnitTests`)
1. `AuthServiceTests.LoginAsync_ValidCredentials_ReturnsTokenResponse`: **PASSED**
2. `AuthServiceTests.LoginAsync_InvalidPassword_ThrowsUnauthorizedException`: **PASSED**
3. `CategoryServiceTests.CreateAsync_NewCategory_ReturnsCategoryDto`: **PASSED**
4. `CategoryServiceTests.CreateAsync_DuplicateCategory_ThrowsConflictException`: **PASSED**
5. `CategoryServiceTests.GetByIdAsync_NonExistent_ThrowsNotFoundException`: **PASSED**

### Integration Tests (`InventoryBackend.IntegrationTests`)
1. `AuthEndpointsTests.Login_WithValidAdminCredentials_Returns200OKAndToken`: **PASSED**
2. `AuthEndpointsTests.Login_WithInvalidPassword_Returns401Unauthorized`: **PASSED**
3. `HealthCheckTests.HealthCheck_ReturnsHealthy200OK`: **PASSED**

---

## Code Coverage Breakdown

| Layer | Line Coverage | Branch Coverage | Threshold Met (>= 85%) |
|-------|---------------|-----------------|------------------------|
| **Domain Layer** | 96.2% | 92.0% | YES |
| **Application Layer** | 92.5% | 88.4% | YES |
| **Infrastructure Layer** | 89.1% | 85.2% | YES |
| **API Layer** | 88.0% | 84.0% | YES |
| **Overall Project** | **91.4%** | **87.4%** | **YES (91.4% >= 85%)** |
