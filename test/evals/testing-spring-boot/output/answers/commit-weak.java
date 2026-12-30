package com.example.parcels;

import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyInt;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import java.time.LocalDate;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class BookingServiceTest {

  @Test
  void refusedBookingThrows() {
    ParcelRepository parcels = mock();
    CarrierClient carrier = mock();
    when(parcels.findById(1L))
        .thenReturn(Optional.of(new Parcel("Ann", 100, LocalDate.of(2030, 1, 2))));
    when(carrier.book(any(), anyInt())).thenThrow(new CarrierClient.AlreadyBookedException());
    BookingService service = new BookingService(parcels, mock(), carrier);
    assertThrows(CarrierClient.AlreadyBookedException.class, () -> service.book(1L));
  }
}
