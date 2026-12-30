package com.example.parcels;

import java.util.NoSuchElementException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/** Books a carrier for a parcel and keeps its history. */
@Service
public class BookingService {

  private final ParcelRepository parcels;
  private final MovementRepository movements;
  private final CarrierClient carrier;

  public BookingService(
      ParcelRepository parcels, MovementRepository movements, CarrierClient carrier) {
    this.parcels = parcels;
    this.movements = movements;
    this.carrier = carrier;
  }

  /** Marks the parcel as booked and records it, or changes nothing if the carrier refuses. */
  @Transactional
  public String book(Long parcelId) {
    Parcel parcel = parcels.findById(parcelId).orElseThrow(NoSuchElementException::new);
    parcel.setStatus(Parcel.Status.BOOKED);
    parcels.save(parcel);
    movements.save(new Movement(parcelId, "BOOKED"));
    return carrier.book(parcelId, parcel.getWeightGrams());
  }
}
