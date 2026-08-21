import { EmployeesService, EmployeesController } from '../src/employees';

describe('EmployeesModule', () => {
  let service: EmployeesService;
  let controller: EmployeesController;

  beforeEach(() => {
    service = new EmployeesService();
    controller = new EmployeesController(service);
  });

  it('should return initial employee list from service', () => {
    const employees = service.findAll();
    expect(employees.length).toBeGreaterThan(0);
    expect(employees[0].name).toBe('Alice Johnson');
  });

  it('should create a new employee via service', () => {
    const newEmp = service.create({ name: 'Bob Marvin', department: 'HR', salary: 80000 });
    expect(newEmp.id).toBeDefined();
    expect(newEmp.name).toBe('Bob Marvin');
    expect(service.findAll().length).toBe(2);
  });

  it('should return all employees via controller', () => {
    const res = controller.findAll();
    expect(res.length).toBeGreaterThan(0);
  });

  it('should create employee via controller', () => {
    const res = controller.create({ name: 'Charlie', department: 'Finance', salary: 90000 });
    expect(res.name).toBe('Charlie');
  });
});
