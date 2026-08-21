export interface Project {
  id: string;
  name: string;
  key: string;
  status: string;
}

export class ProjectsService {
  private projects: Project[] = [
    { id: '1', name: 'Alpha Migration', key: 'ALPHA', status: 'In Progress' }
  ];

  findAll(): Project[] {
    return this.projects;
  }

  create(name: string, key: string): Project {
    const proj: Project = {
      id: String(this.projects.length + 1),
      name,
      key,
      status: 'Planning'
    };
    this.projects.push(proj);
    return proj;
  }
}
