package com.system.mapper;

import com.system.entity.OperationLog;
import java.util.List;

public interface OperationLogMapper {
    int insert(OperationLog log);
    
    List<OperationLog> findAll();
}

