import { ProjectsService } from '../src/projects';

describe('ProjectsService', () => {
  let service: ProjectsService;

  beforeEach(() => {
    service = new ProjectsService();
  });

  it('should return initial projects', () => {
    const projs = service.findAll();
    expect(projs.length).toBe(1);
    expect(projs[0].key).toBe('ALPHA');
  });

  it('should create new project', () => {
    const p = service.create('Beta System', 'BETA');
    expect(p.id).toBe('2');
    expect(p.name).toBe('Beta System');
  });
});
