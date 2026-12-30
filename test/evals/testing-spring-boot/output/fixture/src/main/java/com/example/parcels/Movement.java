package com.example.parcels;

import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;

/** One entry in a parcel's history. */
@Entity
public class Movement {

  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  private Long id;

  private Long parcelId;

  private String event;

  protected Movement() {}

  public Movement(Long parcelId, String event) {
    this.parcelId = parcelId;
    this.event = event;
  }

  public Long getParcelId() {
    return parcelId;
  }

  public String getEvent() {
    return event;
  }
}
