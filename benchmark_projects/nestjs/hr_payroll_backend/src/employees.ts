import { Injectable, Controller, Get, Post, Body } from '@nestjs/common';

export interface Employee {
  id: string;
  employeeCode: string;
  name: string;
  department: string;
  salary: number;
}

export class CreateEmployeeDto {
  name: string;
  department: string;
  salary: number;
}

@Injectable()
export class EmployeesService {
  private employees: Employee[] = [
    { id: '1', employeeCode: 'EMP-001', name: 'Alice Johnson', department: 'Engineering', salary: 95000 }
  ];

  findAll(): Employee[] {
    return this.employees;
  }

  create(dto: CreateEmployeeDto): Employee {
    const emp: Employee = {
      id: String(this.employees.length + 1),
      employeeCode: `EMP-00${this.employees.length + 1}`,
      name: dto.name,
      department: dto.department,
      salary: dto.salary,
    };
    this.employees.push(emp);
    return emp;
  }
}

@Controller('api/v1/employees')
export class EmployeesController {
  constructor(private readonly employeesService: EmployeesService) {}

  @Get()
  findAll(): Employee[] {
    return this.employeesService.findAll();
  }

  @Post()
  create(@Body() dto: CreateEmployeeDto): Employee {
    return this.employeesService.create(dto);
  }
}
