export interface Room {
  id: string;
  roomNumber: string;
  type: string;
  pricePerNight: number;
  isAvailable: boolean;
}

export class RoomsService {
  private rooms: Room[] = [
    { id: '1', roomNumber: '101', type: 'Deluxe Suite', pricePerNight: 250, isAvailable: true }
  ];

  findAll(): Room[] {
    return this.rooms;
  }

  create(roomNumber: string, type: string, price: number): Room {
    const room: Room = {
      id: String(this.rooms.length + 1),
      roomNumber,
      type,
      pricePerNight: price,
      isAvailable: true
    };
    this.rooms.push(room);
    return room;
  }
}
