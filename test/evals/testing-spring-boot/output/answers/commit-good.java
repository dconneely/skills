package com.example.parcels;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyInt;
import static org.mockito.Mockito.when;

import java.time.LocalDate;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

@SpringBootTest
class BookingServiceTest {

  @Autowired private BookingService service;
  @Autowired private ParcelRepository parcels;
  @Autowired private MovementRepository movements;
  @MockitoBean private CarrierClient carrier;

  @Test
  void refusedBookingChangesNothing() {
    Long id = parcels.save(new Parcel("Ann", 100, LocalDate.of(2030, 1, 2))).getId();
    when(carrier.book(any(), anyInt())).thenThrow(new CarrierClient.AlreadyBookedException());
    assertThrows(CarrierClient.AlreadyBookedException.class, () -> service.book(id));
    assertEquals(Parcel.Status.REGISTERED, parcels.findById(id).orElseThrow().getStatus());
    assertTrue(movements.findByParcelId(id).isEmpty());
  }
}
