package com.system.mapper;

import com.system.entity.Admin;
import org.apache.ibatis.annotations.Param;

public interface AdminMapper {
    Admin findByUsername(@Param("username") String username);
    
    Admin findById(@Param("id") Long id);
}

