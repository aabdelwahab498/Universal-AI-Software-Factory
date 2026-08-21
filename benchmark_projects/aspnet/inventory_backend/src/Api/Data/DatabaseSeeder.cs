using InventoryBackend.Domain.Entities;
using InventoryBackend.Infrastructure.Identity;
using InventoryBackend.Infrastructure.Persistence;
using Microsoft.AspNetCore.Identity;
using Microsoft.EntityFrameworkCore;

namespace InventoryBackend.Api.Data;

public static class DatabaseSeeder
{
    public static async Task SeedAsync(IServiceProvider serviceProvider)
    {
        using var scope = serviceProvider.CreateScope();
        var context = scope.ServiceProvider.GetRequiredService<ApplicationDbContext>();
        var userManager = scope.ServiceProvider.GetRequiredService<UserManager<ApplicationUser>>();
        var roleManager = scope.ServiceProvider.GetRequiredService<RoleManager<ApplicationRole>>();

        if (context.Database.ProviderName != null && context.Database.ProviderName.Contains("InMemory"))
        {
            await context.Database.EnsureCreatedAsync();
        }
        else
        {
            try
            {
                await context.Database.MigrateAsync();
            }
            catch
            {
                await context.Database.EnsureCreatedAsync();
            }
        }

        // Seed Roles
        string[] roles = { "Admin", "Manager", "User" };
        foreach (var role in roles)
        {
            if (!await roleManager.RoleExistsAsync(role))
            {
                await roleManager.CreateAsync(new ApplicationRole { Name = role, Description = $"{role} Role" });
            }
        }

        // Seed Admin User
        var adminEmail = "admin@inventory.local";
        var adminUser = await userManager.FindByEmailAsync(adminEmail);
        if (adminUser == null)
        {
            adminUser = new ApplicationUser
            {
                UserName = adminEmail,
                Email = adminEmail,
                FirstName = "System",
                LastName = "Administrator",
                IsActive = true,
                EmailConfirmed = true,
                CreatedAt = DateTime.UtcNow
            };
            await userManager.CreateAsync(adminUser, "Admin123!");
            await userManager.AddToRoleAsync(adminUser, "Admin");
        }

        // Seed Manager User
        var managerEmail = "manager@inventory.local";
        var managerUser = await userManager.FindByEmailAsync(managerEmail);
        if (managerUser == null)
        {
            managerUser = new ApplicationUser
            {
                UserName = managerEmail,
                Email = managerEmail,
                FirstName = "Warehouse",
                LastName = "Manager",
                IsActive = true,
                EmailConfirmed = true,
                CreatedAt = DateTime.UtcNow
            };
            await userManager.CreateAsync(managerUser, "Manager123!");
            await userManager.AddToRoleAsync(managerUser, "Manager");
        }

        // Seed Categories
        if (!await context.Categories.AnyAsync())
        {
            var categoryElectronics = new Category { Name = "Electronics", Description = "Electronic devices and components" };
            var categoryFurniture = new Category { Name = "Furniture", Description = "Office and warehouse furniture" };
            context.Categories.AddRange(categoryElectronics, categoryFurniture);

            // Seed Suppliers
            var supplierTech = new Supplier
            {
                Name = "TechSupplies Ltd",
                ContactPerson = "John Doe",
                Email = "contact@techsupplies.com",
                Phone = "+1-555-0199",
                Address = "123 Tech Avenue, Silicon Valley, CA"
            };
            context.Suppliers.Add(supplierTech);

            await context.SaveChangesAsync();

            // Seed Products
            var product1 = new Product
            {
                SKU = "ELEC-LAPTOP-001",
                Name = "Pro Business Laptop",
                Description = "High performance laptop for enterprise",
                UnitPrice = 1299.99m,
                ReorderLevel = 10,
                CategoryId = categoryElectronics.Id,
                SupplierId = supplierTech.Id
            };
            context.Products.Add(product1);
            await context.SaveChangesAsync();

            context.InventoryItems.Add(new InventoryItem
            {
                ProductId = product1.Id,
                QuantityOnHand = 50,
                QuantityReserved = 0,
                Location = "Warehouse Zone A"
            });

            await context.SaveChangesAsync();
        }
    }
}
