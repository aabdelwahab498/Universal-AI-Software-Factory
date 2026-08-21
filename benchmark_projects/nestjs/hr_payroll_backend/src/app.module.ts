import { Module } from '@nestjs/common';
import { EmployeesController, EmployeesService } from './employees';

@Module({
  imports: [],
  controllers: [EmployeesController],
  providers: [EmployeesService],
})
export class AppModule {}
