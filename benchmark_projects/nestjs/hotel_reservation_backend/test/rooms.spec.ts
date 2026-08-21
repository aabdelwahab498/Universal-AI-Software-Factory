import { RoomsService } from '../src/rooms';

describe('RoomsService', () => {
  let service: RoomsService;

  beforeEach(() => {
    service = new RoomsService();
  });

  it('should return initial rooms', () => {
    const rooms = service.findAll();
    expect(rooms.length).toBe(1);
    expect(rooms[0].roomNumber).toBe('101');
  });

  it('should create new room', () => {
    const r = service.create('202', 'Executive Suite', 400);
    expect(r.id).toBe('2');
    expect(r.roomNumber).toBe('202');
  });
});
