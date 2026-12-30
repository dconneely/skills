package com.example.parcels;

import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import java.time.LocalDate;

/** A parcel waiting for collection or on its way. */
@Entity
public class Parcel {

  /** Where a parcel is. */
  public enum Status { REGISTERED, BOOKED, DELIVERED }

  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  private Long id;

  private String recipient;

  private int weightGrams;

  private LocalDate due;

  @Enumerated(EnumType.STRING)
  private Status status = Status.REGISTERED;

  protected Parcel() {}

  public Parcel(String recipient, int weightGrams, LocalDate due) {
    this.recipient = recipient;
    this.weightGrams = weightGrams;
    this.due = due;
  }

  public Long getId() {
    return id;
  }

  public String getRecipient() {
    return recipient;
  }

  public int getWeightGrams() {
    return weightGrams;
  }

  public LocalDate getDue() {
    return due;
  }

  public Status getStatus() {
    return status;
  }

  public void setStatus(Status status) {
    this.status = status;
  }
}
