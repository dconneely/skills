package com.example.parcels;

import java.time.LocalDate;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

/** Stores parcels. */
public interface ParcelRepository extends JpaRepository<Parcel, Long> {

  /** Parcels due before a day and not delivered, the longest overdue first. */
  @Query("""
      select p from Parcel p
      where p.due < :day and p.status <> com.example.parcels.Parcel.Status.DELIVERED
      order by p.due asc
      """)
  List<Parcel> findOverdue(LocalDate day);
}
